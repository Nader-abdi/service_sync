import decimal
import logging
import time
from typing import Any, Sequence

from pp_python_libs.crypto import CryptoConfig, get_decrypted_key
from pydantic import SecretBytes
from sqlalchemy import Connection, Engine, RowMapping, text

from components.db.mysql import get_db_engine
from components.models import (
    CustomRate,
    DependentService,
    DependentServiceChecked,
    InternalProviderInfo,
    Panel,
    Service,
    ServiceSyncType,
)
from components.monitors import site24_cron_monitor
from components.price_calculator import count_provider_rate_rounded
from components.user_levels_discount import get_user_level_discount, is_levels_module_active
from config import config

PRICE_LIMIT = 2147483647
RATE_FORMAT = 4
CRYPTO_CONFIG = CryptoConfig(
    master_key=SecretBytes(config['master_key'].encode()),
    key_size=config['key_size'],
    block_size=config['block_size'],
)


def get_internal_providers_dbs(connection: Connection) -> dict[int, InternalProviderInfo]:
    query = """
    SELECT
        additional_services.provider_id as provider_id,
        project.db as db,
        project.id as panel_id
    FROM additional_services
    LEFT JOIN project ON project.site = additional_services.name
    WHERE
        additional_services.type = 1
        AND project.act = 1
        AND project.id IS NOT NULL;
    """
    result_raw = connection.execute(text(query)).mappings().all()
    result: dict[int, InternalProviderInfo] = {}
    for row in result_raw:
        result[row['provider_id']] = InternalProviderInfo(
            provider_id=row['provider_id'],
            panel_id=row['panel_id'],
            db=row['db'],
        )

    return result


def get_active_panels(connection: Connection) -> list[Panel]:
    query = "SELECT id, db, service_auto_rate_format, site FROM project where act = 1 and db <> '';"
    result = connection.execute(text(query)).mappings().all()
    return [
        Panel(
            id=row['id'],
            db=row['db'],
            site=row['site'],
            service_auto_rate_format=row['service_auto_rate_format'],
        ) for row in result
    ]


def get_internal_providers_ids(connection: Connection, db_name: str) -> Sequence[RowMapping]:
    query = f"""
    SELECT provider_id FROM `{db_name}`.`services` where act = 1 and auto_rate = 1 and deleted = 0 group by provider_id
    """
    result = connection.execute(text(query)).mappings().all()
    return result


def insert_to_service_sync_queue(connection: Connection, services: list[DependentServiceChecked]) -> None:
    query = """
    INSERT INTO panel_service_update
    (`provider_id`, `service_id`, `rate`, `min`, `max`, `act`, `status`, `run_count`,
    `created_at`, `updated_at`, `processing_time`, `type`)
    VALUES
    (:provider_id, :service_id, :price, :min, :max, :act, 0, 0,
    unix_timestamp(), unix_timestamp(), NULL, :type);
    """
    data: list[dict[str, Any]] = [
        {
            'provider_id': service.panel_service.provider_id,
            'service_id': service.provider_service.id,
            'price': service.provider_rate_counted,
            'min': service.provider_service.min,
            'max': service.provider_service.max,
            'act': service.provider_service.act,
            'type': ServiceSyncType.SERVICE_SYNC_CHECKER,
        } for service in services
    ]
    connection.execute(text(query), data)


def get_user_discount(connection: Connection, apikey_hash: str, panel_db: str) -> decimal.Decimal | None:
    query = f"""SELECT id, discount FROM `{panel_db}`.`users` WHERE `users`.apikey_hash = :apikey LIMIT 1;"""
    result = connection.execute(text(query), {'apikey': apikey_hash}).mappings().one_or_none()

    discount: decimal.Decimal | None = None
    if result is not None and 'discount' in result:
        discount = decimal.Decimal(result['discount'])
    return discount


def get_provider_services(
        connection: Connection,
        provider: InternalProviderInfo,
        panel: Panel,
) -> list[DependentService]:
    query = f"""
        SELECT
            panel_services.id AS panel_service_id,
            panel_services.provider_id AS panel_provider_id,
            panel_services.provider_rate AS panel_provider_rate,
            panel_services.min AS panel_min,
            panel_services.max AS panel_max,
            panel_services.act AS panel_act,
            panel_services.price AS panel_price,

            provider_services.id AS provider_service_id,
            provider_services.provider_id AS provider_provider_id,
            provider_services.provider_rate AS provider_provider_rate,
            provider_services.min AS provider_min,
            provider_services.max AS provider_max,
            provider_services.act AS provider_act,
            provider_services.price AS provider_price

        FROM {panel.db}.services AS panel_services
        LEFT JOIN {provider.db}.services provider_services ON provider_services.id = panel_services.provider_service_id
        WHERE
            panel_services.provider_id = :provider_id
            AND panel_services.auto_rate = 1
            AND panel_services.act = 1
            AND panel_services.deleted = 0
            AND provider_services.deleted = 0;
        """
    rows = connection.execute(text(query), {'provider_id': provider.provider_id}).mappings().all()
    services = [
        DependentService(
            panel_service=Service(
                id=row['panel_service_id'],
                price=row['panel_price'],
                provider_id=row['panel_provider_id'],
                provider_rate=row['panel_provider_rate'],
                min=row['panel_min'],
                max=row['panel_max'],
                act=row['panel_act'],
            ),
            provider_service=Service(
                id=row['provider_service_id'],
                price=row['provider_price'],
                provider_id=row['provider_provider_id'],
                provider_rate=row['provider_provider_rate'],
                min=row['provider_min'],
                max=row['provider_max'],
                act=row['provider_act'],
            )
        ) for row in rows
    ]
    return services


def validate_dependent_price(
        panel_service: Service,
        provider_service: Service,
        custom_rate: CustomRate | None,
        discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
        service_auto_rate_format: int,
) -> tuple[bool, decimal.Decimal]:
    """
    Validate the price of the dependent services.

    Errors are considered as "valid" result to avoid creating sync tasks multiple times.

    :param panel_service:
    :param provider_service:
    :param custom_rate:
    :param discount:
    :param user_level_discount:
    :param service_auto_rate_format:
    :return:
    """
    try:
        expected_provider_rate = count_provider_rate_rounded(
            provider_service.price,
            custom_rate,
            discount,
            user_level_discount,
            service_auto_rate_format,
        )

        if expected_provider_rate == 0 or expected_provider_rate > PRICE_LIMIT:
            return True, expected_provider_rate

        return expected_provider_rate == panel_service.provider_rate, expected_provider_rate
    except Exception as e:
        logging.exception(e)
        return True, decimal.Decimal(0)


def select_incompatible_price_services(
        dependent_services: list[DependentService],
        custom_rates: dict[int, CustomRate],
        discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
        service_auto_rate_format: int,
) -> list[DependentServiceChecked]:
    incompatible_price_services = []
    for pair in dependent_services:
        is_valid, provider_rate_counted = validate_dependent_price(
            pair.panel_service,
            pair.provider_service,
            custom_rates.get(pair.provider_service.id, None),
            discount,
            user_level_discount,
            service_auto_rate_format,
        )
        if not is_valid:
            incompatible_price_services.append(
                DependentServiceChecked(
                    panel_service=pair.panel_service,
                    provider_service=pair.provider_service,
                    provider_rate_counted=provider_rate_counted,
                )
            )
    return incompatible_price_services


def get_panel_users_key(connection: Connection, panel_id: int) -> dict:
    query = "SELECT login_hash, provider_id FROM user_services where panel_id = :panel_id"
    raw_results = connection.execute(text(query), {'panel_id': panel_id}).mappings().all()
    return {raw_result['provider_id']: raw_result['login_hash'] for raw_result in raw_results}


def get_panel_custom_rates(
        connection: Connection,
        apikey_encrypted: str,
        panel_db: str,
) -> tuple[dict[int, CustomRate], decimal.Decimal | None]:
    result = {}
    discount = None
    query = f"""
    SELECT
    user_prices.sid as service_id,
    user_prices.price as price,
    user_prices.percent as percent FROM `{panel_db}`.`user_prices`
    left join `{panel_db}`.`users` on users.id = user_prices.uid
    where `users`.apikey_hash = :apikey and user_prices.price is not null;
    """

    try:
        apikey = get_decrypted_key(apikey_encrypted.encode(), CRYPTO_CONFIG)

        raw_results = connection.execute(text(query), {'apikey': apikey}).mappings().all()

        discount = get_user_discount(connection, apikey, panel_db)
        result = {
            raw_result['service_id']: CustomRate(price=raw_result['price'], percent=raw_result['percent'])
            for raw_result in raw_results
        }
    except Exception:
        logging.exception(f"Provider: {panel_db}: failed to get custom rates")

    return result, discount


def insert_to_error_logs(connection: Connection, data: list) -> None:
    sql = """INSERT INTO panel_service_sync_errors
    (panel_id, service_id, provider_id, provider_service_id, provider_rate,
    provider_rate_counted, created_at)
    VALUES
    (:panel_id, :service_id, :provider_id, :provider_service_id, :provider_rate,
    :provider_rate_counted, unix_timestamp())
    """

    try:
        connection.execute(text(sql), data)
    except Exception as e:
        logging.exception(e)


def prepare_logs_data(panel_id: int, provider_id: int, service: DependentServiceChecked) -> dict[str, Any]:
    return {
        'panel_id': panel_id,
        'service_id': service.panel_service.id,
        'provider_id': provider_id,
        'provider_service_id': service.provider_service.id,
        'provider_rate': service.panel_service.provider_rate,
        'provider_rate_counted': service.provider_rate_counted,
    }


def get_user_by_apikey_encoded(connection: Connection, apikey_encoded: str, provider_db: str) -> dict | None:
    apikey = get_decrypted_key(apikey_encoded.encode(), CRYPTO_CONFIG)
    query = f"""
    SELECT spent FROM `{provider_db}`.`users`
    WHERE `users`.apikey_hash = :apikey and `users`.apikey_hash is not null and `users`.apikey_hash <> ""
    """
    result = connection.execute(text(query), {'apikey': apikey}).mappings().one_or_none()
    return dict(result) if result else None


def check_panel_provider_services(
        connection: Connection,
        panel: Panel,
        provider: InternalProviderInfo,
        provider_key: str,
        insert_sync_tasks: bool,
) -> list:
    logs_data: list[dict[str, Any]] = []

    custom_rates, discount = get_panel_custom_rates(connection, provider_key, provider.db)
    user_level_discount = None

    user = get_user_by_apikey_encoded(connection, provider_key, provider.db)
    if not user:
        return logs_data

    try:
        level_module_check = is_levels_module_active(connection, provider.panel_id)
        if level_module_check:
            user_level_discount = get_user_level_discount(
                connection,
                float(user['spent']),
                provider.db,
            )

    except Exception as e:
        logging.exception(e)
        user_level_discount = None

    services = get_provider_services(
        connection,
        provider,
        panel,
    )

    incompatible_services: list[DependentServiceChecked] = select_incompatible_price_services(
        services,
        custom_rates,
        discount,
        user_level_discount,
        RATE_FORMAT,
    )

    if incompatible_services:
        for service in incompatible_services:
            log_record = prepare_logs_data(panel.id, provider.provider_id, service)
            logs_data.append(log_record)

        if insert_sync_tasks:
            insert_to_service_sync_queue(connection, incompatible_services)
            connection.commit()

    return logs_data

def check_panel_services(
        connection: Connection,
        panel: Panel,
        providers: dict[int, InternalProviderInfo],
        insert_sync_tasks: bool,
) -> None:
    logs_data = []
    panel_internal_providers = get_internal_providers_ids(connection, panel.db)
    providers_keys = get_panel_users_key(connection, panel.id)

    for provider in panel_internal_providers:
        provider_id = provider['provider_id']

        provider_key: str | None = providers_keys.get(provider_id, None)
        if provider_key is None:
            continue

        if provider_id not in providers:
            continue

        provider_info = providers[provider_id]

        provider_logs = check_panel_provider_services(
            connection,
            panel,
            provider_info,
            provider_key,
            insert_sync_tasks,
        )

        logs_data.extend(provider_logs)

    if logs_data:
        logging.info(panel.site)
        insert_to_error_logs(connection, logs_data)
        connection.commit()


def main(insert_sync_tasks: bool) -> None:
    db_config = config['db'][0]
    engine: Engine = get_db_engine(
        host=db_config['host'],
        username=db_config['user'],
        password=db_config['password'],
        port=db_config['port'] if 'port' in db_config else 3306,
        database=db_config['database'],
    )
    with engine.connect() as connection:
        active_panels = get_active_panels(connection)
        providers = get_internal_providers_dbs(connection)
        for panel in active_panels:
            check_panel_services(
                connection,
                panel,
                providers,
                insert_sync_tasks,
            )


@site24_cron_monitor(config.get('service_sync_v2', {}).get('service_sync_checker_monitor', ''))
def run(insert_sync_tasks: bool = False) -> None:
    start_time = time.time()
    main(insert_sync_tasks)
    logging.info(f'Script executed for {time.time() - start_time} seconds.')

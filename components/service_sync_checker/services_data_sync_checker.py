import decimal
import logging
import time
from typing import Any, Sequence

import pydantic_core
from confluent_kafka import Producer
from sentry_sdk import monitor
from sqlalchemy import Connection, Engine, RowMapping, text

from components.db.mysql import get_db_engine
from components.enums import ServiceSyncType
from components.models.helpers import DependentService, DependentServiceChecked
from components.models.kafka import KafkaTopics, PanelServiceUpdateEvent
from components.models.panel import Category, User
from components.models.panel.service import BaseService
from components.models.panels import InternalProviderInfo, Panel
from components.repositories.discounts import UserDiscountRepository, UserNotFoundError
from components.repositories.users import UsersRepository
from components.services.service_price_calculator import ServicePriceCalculator
from components.services.service_sync import ServiceSync
from config import config
from config.models import DBConfigMySQL

PRICE_LIMIT = 2147483647

# Refill checking (refill_type/refill_days) is a young check (added 2026-07-28) that does a full,
# stateless rescan every run, so its first-ever pass (or any pass after a long pause) can surface an
# entire history's worth of drift at once. Price/act/cancel checks have run continuously for a long
# time and only ever accumulate a small incremental drift between runs, so they are left uncapped.
MAX_REFILL_ONLY_SYNC_TASKS_PER_RUN = 20000


class SyncTaskLimiter:
    """
    Caps how many refill-only mismatches get queued for sync in a single checker run, so a large
    historical backlog (e.g. from newly enabling a check) drains gradually across runs instead of
    flooding the sync queue at once. Price/act/cancel mismatches are never capped.
    """

    def __init__(self, max_refill_only_tasks: int | None) -> None:
        self.remaining_refill_only_tasks = max_refill_only_tasks

    def apply(self, services: list["DependentServiceChecked"]) -> list["DependentServiceChecked"]:
        if self.remaining_refill_only_tasks is None:
            return services

        allowed: list["DependentServiceChecked"] = []
        for service in services:
            if not service.is_refill_only_mismatch:
                allowed.append(service)
            elif self.remaining_refill_only_tasks > 0:
                allowed.append(service)
                self.remaining_refill_only_tasks -= 1
        return allowed


def get_internal_providers_dbs(connection: Connection) -> dict[int, InternalProviderInfo]:
    query = """
    SELECT
        additional_services.provider_id as provider_id,
        additional_services.service_auto_status as service_auto_status,
        project.db as db,
        project.id as panel_id
    FROM additional_services
    LEFT JOIN project ON project.id = additional_services.panel_id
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
            service_auto_status=row['service_auto_status'],
        )

    return result


def get_active_panels(connection: Connection) -> list[Panel]:
    query = "SELECT id, db, act, service_auto_rate_format, site, currency_code FROM project where act = 1 and db <> '';"
    result = connection.execute(text(query)).mappings().all()
    return [
        Panel(
            id=row['id'],
            db=row['db'],
            act=row['act'],
            site=row['site'],
            service_auto_rate_format=row['service_auto_rate_format'],
            currency_code=row['currency_code'],
        ) for row in result
    ]


def get_internal_providers_ids(connection: Connection, db_name: str) -> Sequence[RowMapping]:
    query = f"""
    SELECT provider_id FROM `{db_name}`.`services` where act = 1 and auto_rate = 1 and deleted = 0 group by provider_id
    """
    result = connection.execute(text(query)).mappings().all()
    return result


def push_to_service_sync_queue(
        kafka_producer: Producer,
        provider: InternalProviderInfo,
        services: list[DependentServiceChecked],
) -> None:
    for service in services:
        kafka_producer.produce(
            KafkaTopics.PANEL_SERVICE_UPDATES,
            PanelServiceUpdateEvent(
                panel_id=provider.panel_id,
                provider_id=provider.provider_id,
                service_id=service.provider_service.id,
                type=ServiceSyncType.SERVICE_SYNC_CHECKER,
            ).model_dump_json(),
        )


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
            panel_services.auto_status AS panel_auto_status,
            panel_services.deleted AS panel_deleted,
            panel_services.hidden_for_users AS panel_hidden_for_users,
            panel_services.cancel AS panel_cancel,
            panel_services.auto_cancel AS panel_auto_cancel,
            panel_services.refill_type AS panel_refill_type,
            panel_services.refill_days AS panel_refill_days,
            panel_services.auto_refill AS panel_auto_refill,

            provider_services.id AS provider_service_id,
            provider_services.provider_id AS provider_provider_id,
            provider_services.provider_rate AS provider_provider_rate,
            provider_services.min AS provider_min,
            provider_services.max AS provider_max,
            provider_services.act AS provider_act,
            provider_services.price AS provider_price,
            provider_services.auto_status AS provider_auto_status,
            provider_services.deleted AS provider_deleted,
            provider_services.hidden_for_users AS provider_hidden_for_users,
            provider_services.cancel AS provider_cancel,
            provider_services.refill_type AS provider_refill_type,
            provider_services.refill_days AS provider_refill_days,

            provider_category.id AS provider_category_id,
            provider_category.act AS provider_category_act

        FROM {panel.db}.services AS panel_services
        LEFT JOIN {provider.db}.services provider_services ON provider_services.id = panel_services.provider_service_id
        LEFT JOIN {provider.db}.category provider_category ON provider_services.cid = provider_category.id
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
            panel_service=BaseService(
                id=row['panel_service_id'],
                price=row['panel_price'],
                provider_id=row['panel_provider_id'],
                provider_rate=row['panel_provider_rate'],
                min=row['panel_min'],
                max=row['panel_max'],
                act=row['panel_act'],
                auto_status=row['panel_auto_status'],
                deleted=row['panel_deleted'],
                hidden_for_users=row['panel_hidden_for_users'],
                cancel=row['panel_cancel'],
                auto_cancel=row['panel_auto_cancel'],
                refill_type=row['panel_refill_type'],
                refill_days=row['panel_refill_days'],
                auto_refill=row['panel_auto_refill'],
            ),
            provider_service=BaseService(
                id=row['provider_service_id'],
                price=row['provider_price'],
                provider_id=row['provider_provider_id'],
                provider_rate=row['provider_provider_rate'],
                min=row['provider_min'],
                max=row['provider_max'],
                act=row['provider_act'],
                auto_status=row['provider_auto_status'],
                deleted=row['provider_deleted'],
                hidden_for_users=row['provider_hidden_for_users'],
                cancel=row['provider_cancel'],
                refill_type=row['provider_refill_type'],
                refill_days=row['provider_refill_days'],
            ),
            provider_category=Category(
                id=row['provider_category_id'],
                act=row['provider_category_act'],
            ) if row['provider_category_id'] else None,
        ) for row in rows
    ]
    return services


def validate_dependent_price(
        expected_provider_rate: decimal.Decimal,
        provider_rate: decimal.Decimal | None,
) -> bool:
    """
    Validate the price of the dependent services.
    """
    if expected_provider_rate == 0 or expected_provider_rate > PRICE_LIMIT:
        return True

    return expected_provider_rate == provider_rate


def select_incompatible_price_services(
        user: User,
        provider: InternalProviderInfo,
        discount_service: UserDiscountRepository,
        dependent_services: list[DependentService],
) -> list[DependentServiceChecked]:
    incompatible_price_services = []
    for pair in dependent_services:
        try:
            custom_rate = discount_service.get_custom_rate_for_user(pair.provider_service.id)
            user_discount = discount_service.get_user_discount()
            user_level_discount = discount_service.get_user_level_discount()

            expected_provider_rate = ServicePriceCalculator.calculate_price_rounded(
                pair.provider_service.price,
                custom_rate,
                user_discount,
                user_level_discount,
            )
            is_valid = validate_dependent_price(
                expected_provider_rate,
                pair.panel_service.provider_rate,
            )
            is_act_valid = pair.panel_service.act == ServiceSync.resolve_service_status(
                user,
                provider,
                pair.provider_service,
                pair.provider_category,
                pair.panel_service,
            )
            is_cancel_valid = (
                not ServiceSync.should_sync_cancel(pair.panel_service, pair.provider_service)
                or pair.panel_service.cancel == pair.provider_service.cancel
            )
            refill_update = ServiceSync.resolve_refill_update(pair.panel_service, pair.provider_service)
            refill_type = refill_update.get('refill_type', pair.panel_service.refill_type)
            refill_days = refill_update.get('refill_days', pair.panel_service.refill_days)
            is_refill_type_not_changed = pair.panel_service.refill_type == refill_type
            is_refill_days_not_changed = pair.panel_service.refill_days == refill_days
            is_refill_changed = not (is_refill_type_not_changed and is_refill_days_not_changed)
            if not (
                is_valid
                and is_act_valid
                and is_cancel_valid
                and is_refill_type_not_changed
                and is_refill_days_not_changed
            ):
                incompatible_price_services.append(
                    DependentServiceChecked(
                        panel_service=pair.panel_service,
                        provider_service=pair.provider_service,
                        provider_category=pair.provider_category,
                        provider_rate_counted=expected_provider_rate,
                        is_refill_only_mismatch=is_valid and is_act_valid and is_cancel_valid and is_refill_changed,
                        additional_data=pydantic_core.to_json({
                            'custom_rate_price': custom_rate.price if custom_rate else None,
                            'custom_rate_percent': custom_rate.percent if custom_rate else None,
                            'user_discount': user_discount,
                            'user_level_discount': user_level_discount,
                            'provider_service_price': pair.provider_service.price,
                            'panel_act': pair.panel_service.act,
                            'panel_auto_status': pair.panel_service.auto_status,
                            'provider_act': pair.provider_service.act,
                            'provider_service_hidden_for_users': pair.provider_service.hidden_for_users,
                            'user_allow_hidden_services': user.allow_hidden_services,
                            'panel_cancel': pair.panel_service.cancel,
                            'panel_auto_cancel': pair.panel_service.auto_cancel,
                            'provider_cancel': pair.provider_service.cancel,
                            'panel_refill_type': pair.panel_service.refill_type,
                            'panel_refill_days': pair.panel_service.refill_days,
                            'panel_auto_refill': pair.panel_service.auto_refill,
                            'provider_refill_type': pair.provider_service.refill_type,
                            'provider_refill_days': pair.provider_service.refill_days,
                        }),
                    )
                )
        except Exception as e:  # pragma: no cover
            logging.exception(e)

    return incompatible_price_services


def get_panel_users_key(connection: Connection, panel_id: int) -> dict:
    query = "SELECT login_hash, provider_id FROM user_services where panel_id = :panel_id"
    raw_results = connection.execute(text(query), {'panel_id': panel_id}).mappings().all()
    return {raw_result['provider_id']: raw_result['login_hash'] for raw_result in raw_results}


def insert_to_error_logs(kafka_producer: Producer, data: list) -> None:
    for record in data:
        kafka_producer.produce(
            'panel_service_sync_errors',
            value=pydantic_core.to_json(record),
        )
    kafka_producer.flush()


def prepare_logs_data(panel_id: int, provider_id: int, service: DependentServiceChecked) -> dict[str, Any]:
    return {
        'panel_id': panel_id,
        'service_id': service.panel_service.id,
        'provider_id': provider_id,
        'provider_service_id': service.provider_service.id,
        'provider_rate': service.panel_service.provider_rate,
        'provider_rate_counted': service.provider_rate_counted,
        'additional_data': service.additional_data,
        'created_at': int(time.time()),
    }


def check_panel_provider_services(
        connection: Connection,
        kafka_producer: Producer,
        panel: Panel,
        provider: InternalProviderInfo,
        provider_key: str,
        insert_sync_tasks: bool,
        limiter: SyncTaskLimiter,
) -> list:
    logs_data: list[dict[str, Any]] = []

    try:
        user = UsersRepository(connection).get_user_by_apikey_encoded(provider_key, provider.db)
        if not user:
            raise UserNotFoundError("User not found, cannot calculate discount.")
        discount_service = UserDiscountRepository(
            panel_id=provider.panel_id,
            panel_db=provider.db,
            user=user,
            connection=connection,
        )
    except UserNotFoundError:
        logging.warning(
            "Panel's %s key is not found among users of provider %s, skipping.",
            panel.site,
            provider.db,
        )
        return logs_data

    services = get_provider_services(
        connection,
        provider,
        panel,
    )

    incompatible_services: list[DependentServiceChecked] = select_incompatible_price_services(
        user,
        provider,
        discount_service,
        services,
    )

    if incompatible_services:
        for service in incompatible_services:
            log_record = prepare_logs_data(panel.id, provider.provider_id, service)
            logs_data.append(log_record)

        if insert_sync_tasks:
            services_to_sync = limiter.apply(incompatible_services)
            if services_to_sync:
                push_to_service_sync_queue(kafka_producer, provider, services_to_sync)
    else:
        pass  # pragma: no cover

    return logs_data

def check_panel_services(
        connection: Connection,
        kafka_producer: Producer,
        panel: Panel,
        providers: dict[int, InternalProviderInfo],
        insert_sync_tasks: bool,
        limiter: SyncTaskLimiter,
) -> None:
    logs_data = []
    panel_internal_providers = get_internal_providers_ids(connection, panel.db)
    providers_keys = get_panel_users_key(connection, panel.id)

    for provider in panel_internal_providers:
        provider_id = provider['provider_id']

        provider_key: str | None = providers_keys.get(provider_id, None)
        if (
                provider_key is None
                or provider_id not in providers
        ):
            continue

        provider_info = providers[provider_id]

        provider_logs = check_panel_provider_services(
            connection,
            kafka_producer,
            panel,
            provider_info,
            provider_key,
            insert_sync_tasks,
            limiter,
        )

        logs_data.extend(provider_logs)

    if logs_data:
        logging.info(panel.site)
        insert_to_error_logs(kafka_producer, logs_data)


def main(
        insert_sync_tasks: bool,
        kafka_producer: Producer,
        max_refill_only_sync_tasks: int | None = MAX_REFILL_ONLY_SYNC_TASKS_PER_RUN,
) -> None:
    db_config = DBConfigMySQL.model_validate(config['db'][0])
    engine: Engine = get_db_engine(db_config)
    limiter = SyncTaskLimiter(max_refill_only_sync_tasks)
    with engine.connect() as connection:
        with connection.begin():
            active_panels = get_active_panels(connection)
            providers = get_internal_providers_dbs(connection)

        for panel in active_panels:
            # one transaction per panel: every read about a panel comes from the same
            # snapshot, and no snapshot outlives the panel it was taken for
            with connection.begin():
                check_panel_services(
                    connection,
                    kafka_producer,
                    panel,
                    providers,
                    insert_sync_tasks,
                    limiter,
                )
    kafka_producer.flush()


@monitor('services-sync-checker')
def run(insert_sync_tasks: bool = False, max_refill_only_sync_tasks: int | None = MAX_REFILL_ONLY_SYNC_TASKS_PER_RUN) -> None:
    start_time = time.time()
    kafka_producer = Producer(
        {
            'bootstrap.servers': ','.join(config['kafka_cluster']['brokers']),
        }
    )
    main(insert_sync_tasks, kafka_producer, max_refill_only_sync_tasks)
    logging.info(f'Script executed for {time.time() - start_time} seconds.')

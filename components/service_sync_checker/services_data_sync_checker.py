import decimal
import functools
import logging
import time
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Callable

import httpx
import mysql.connector as connector
from mysql.connector.cursor import MySQLCursorDict
from pp_python_libs.crypto import CryptoConfig, get_decrypted_key
from pydantic import SecretBytes

from components.user_levels_discount import get_user_level_discount, is_levels_module_active
from config import config

PRICE_LIMIT = 2147483647
RATE_FORMAT = 4
CRYPTO_CONFIG = CryptoConfig(
    master_key=SecretBytes(config['master_key'].encode()),
    key_size=config['key_size'],
    block_size=config['block_size'],
)


def get_internal_providers_dbs(cursor: MySQLCursorDict) -> dict[int, dict[str, Any]]:
    query = """
    SELECT additional_services.provider_id as id, project.db as db, project.id as panel_id
    FROM panels.additional_services
    left join panels.project on project.site = additional_services.name
    where additional_services.type = 1 and project.act = 1 and project.id is not null;
    """
    cursor.execute(query)
    result_raw: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]
    result: dict[int, dict[str, Any]] = {}
    for row in result_raw:
        result[row['id']] = {
            'db': row['db'],
            'panel_id': row['panel_id']
        }

    return result


def get_or_pass(client: httpx.Client, *args: Any, **kwargs: Any) -> None:
    try:
        client.get(*args, **kwargs)
    except (httpx.HTTPError, httpx.StreamError):
        pass
    except Exception as e:
        logging.exception(e)


def site24_cron_monitor(url: str, start: str = 'start', end: str = 'end') -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: list, **kwargs: dict) -> Any:
            client = httpx.Client()
            if url:
                get_or_pass(client, url=f'{url}/{start}')

            result = func(*args, **kwargs)

            if url:
                get_or_pass(client, url=f'{url}/{end}')
            return result
        return wrapper
    return decorator


def get_active_panels(cursor: MySQLCursorDict) -> list[dict[str, Any]]:
    query = '''SELECT id, db, service_auto_rate_format, site FROM `panels`.`project` where act = 1 and db <> '';'''
    cursor.execute(query)
    result: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]
    return result


def get_internal_providers_ids(cursor: MySQLCursorDict, db_name: str) -> list[dict[str, int]]:
    query = f'''
    SELECT provider_id FROM `{db_name}`.`services` where act = 1 and auto_rate = 1 and deleted = 0 group by provider_id
    '''
    cursor.execute(query)
    result: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]
    return result


def insert_to_service_sync_queue(cursor: MySQLCursorDict, query_result: list) -> None:
    query = """
    INSERT INTO `panels`.`panel_service_update`
    (`provider_id`, `service_id`, `rate`, `min`, `max`, `act`, `status`, `run_count`,
    `created_at`, `updated_at`, `processing_time`, `type`)
    VALUES
    (%(provider_id)s, %(service_id)s, %(price)s, %(min)s, %(max)s, %(act)s, 0, 0,
    unix_timestamp(), unix_timestamp(), NULL, 6);
    """  # todo: import type from constants
    cursor.executemany(query, query_result)


def get_user_discount(cursor: MySQLCursorDict, apikey_hash: str, panel_db: str) -> decimal.Decimal | None:
    query = f'''SELECT id, discount FROM `{panel_db}`.`users` WHERE `users`.apikey_hash=%(apikey)s LIMIT 1;'''
    cursor.execute(query, {'apikey': apikey_hash})
    result = cursor.fetchone()

    discount: decimal.Decimal | None = None
    if result is not None and 'discount' in result:
        discount = decimal.Decimal(result['discount'])  # type: ignore[arg-type]
    return discount


def count_price(
        original_rate: decimal.Decimal,
        custom_rate_row: dict,
        discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
) -> decimal.Decimal:
    price = original_rate
    if custom_rate_row:
        if custom_rate_row['percent'] == 1:
            price = (price / 100) * custom_rate_row['price']
        else:
            price = custom_rate_row['price']
    elif discount:
        price = price - price * (discount / 100)
    elif user_level_discount:
        price = price - price * (user_level_discount / 100)

    return price


def select_incompatible_price_services(
        cursor: MySQLCursorDict,
        panel_db: str,
        provider_db: str,
        provider_id: int,
        custom_rates: dict,
        discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
        service_auto_rate_format: int,
) -> list[dict[str, Any]]:
    query = f"""
    SELECT provider_services.id as service_id,
        panel_services.id as panel_service_id,
        provider_services.min as min,
        panel_services.provider_id as provider_id,
        provider_services.act as act,
        provider_services.max as max,
        provider_services.price as price,
        panel_services.provider_rate as panel_provider_rate from {panel_db}.services as panel_services
    left join {provider_db}.services provider_services on provider_services.id = panel_services.provider_service_id
    where panel_services.provider_id = {provider_id} and panel_services.auto_rate = 1 and panel_services.act = 1
    and panel_services.deleted = 0 and provider_services.deleted = 0;
    """
    cursor.execute(query)
    provider_services: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]

    incompatible_price_services = []
    for provider_service in provider_services:
        try:
            price = count_price(
                provider_service['price'],
                custom_rates.get(provider_service['service_id'], None),
                discount,
                user_level_discount,
            )
            rounding_precision = Decimal(10)**-service_auto_rate_format
            price = price.quantize(rounding_precision, ROUND_HALF_UP)
            provider_service['counted_price'] = price

            if price == 0 or price > PRICE_LIMIT:
                continue

            if price != provider_service['panel_provider_rate']:
                incompatible_price_services.append(provider_service)
        except Exception as e:
            logging.exception(e)
            continue
    return incompatible_price_services


def get_panel_users_key(cursor: MySQLCursorDict, panel_id: int) -> dict:
    query = '''SELECT login_hash, provider_id FROM `panels`.`user_services` where panel_id = %(panel_id)s'''
    cursor.execute(query, {'panel_id': panel_id})
    raw_results: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]
    return {raw_result['provider_id']: raw_result['login_hash'] for raw_result in raw_results}


def get_panel_custom_rates(
        cursor: MySQLCursorDict,
        apikey_encrypted: str,
        panel_db: str,
) -> tuple[dict, decimal.Decimal | None]:
    result = {}
    discount = None
    query = f"""
    SELECT
    user_prices.sid as service_id,
    user_prices.price as price,
    user_prices.percent as percent FROM `{panel_db}`.`user_prices`
    left join `{panel_db}`.`users` on users.id = user_prices.uid
    where `users`.apikey_hash=%(apikey)s and user_prices.price is not null;
    """

    try:
        apikey = get_decrypted_key(apikey_encrypted.encode(), CRYPTO_CONFIG)

        cursor.execute(query, {'apikey': apikey})
        raw_results: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]

        discount = get_user_discount(cursor, apikey, panel_db)
        result = {
            raw_result['service_id']: {
                'price': raw_result['price'],
                'percent': raw_result['percent']}
            for raw_result in raw_results
        }
    except Exception:
        logging.exception(f"Provider: {panel_db}: failed to get custom rates")

    return result, discount


def insert_to_error_logs(cursor: MySQLCursorDict, data: list) -> None:
    sql = """INSERT INTO panels.panel_service_sync_errors
    (panel_id, service_id, provider_id, provider_service_id, provider_rate,
    provider_rate_counted, created_at)
    VALUES
    (%(panel_id)s, %(service_id)s, %(provider_id)s, %(provider_service_id)s, %(provider_rate)s,
    %(provider_rate_counted)s, unix_timestamp())
    """

    try:
        cursor.executemany(sql, data)
    except Exception as e:
        logging.exception(e)


def prepare_logs_data(panel_id: int, provider_id: int, service: dict) -> dict[str, Any]:
    return {
        'panel_id': panel_id,
        'service_id': service['panel_service_id'],
        'provider_id': provider_id,
        'provider_service_id': service['service_id'],
        'provider_rate': service['panel_provider_rate'],
        'provider_rate_counted': service['counted_price']
    }


def get_user_by_apikey_encoded(cursor: MySQLCursorDict, apikey_encoded: str, provider_db: str) -> dict | None:
    apikey = get_decrypted_key(apikey_encoded.encode(), CRYPTO_CONFIG)
    query = f"""
    SELECT spent FROM `{provider_db}`.`users`
    WHERE `users`.apikey_hash=%(apikey)s and `users`.apikey_hash is not null and `users`.apikey_hash <> ""
    """
    cursor.execute(query, {'apikey': apikey})
    return cursor.fetchone()


@site24_cron_monitor(config.get('service_sync_v2', {}).get('service_sync_checker_monitor', ''))
def main(insert_sync_tasks: bool) -> None:
    db_config = config['db'][0]
    connection = connector.connect(
        host=db_config['host'],
        user=db_config['user'],
        passwd=db_config['password'],
        port=db_config['port'] if 'port' in db_config else 3306
    )
    try:
        cursor: MySQLCursorDict = connection.cursor(dictionary=True)  # type: ignore[assignment]
        active_panels = get_active_panels(cursor)
        providers_dbs = get_internal_providers_dbs(cursor)
        for panel in active_panels:
            logs_data = []
            unsynchronized_services_flag = False
            internal_providers = get_internal_providers_ids(cursor, panel['db'])
            providers_keys = get_panel_users_key(cursor, panel['id'])

            for provider_id in internal_providers:
                provider_key = providers_keys.get(provider_id['provider_id'], None)
                if not provider_key:
                    continue

                if provider_id['provider_id'] in providers_dbs:
                    provider_db = providers_dbs[provider_id['provider_id']]['db']
                    inner_provider_panel_id = providers_dbs[provider_id['provider_id']]['panel_id']

                    custom_rates, discount = get_panel_custom_rates(cursor, provider_key, provider_db)
                    user_level_discount = None

                    user = get_user_by_apikey_encoded(cursor, provider_key, provider_db)
                    if not user:
                        continue

                    try:
                        level_module_check = is_levels_module_active(cursor, inner_provider_panel_id)
                        if level_module_check:
                            user_level_discount = get_user_level_discount(
                                cursor,
                                float(user['spent']),
                                provider_db
                            )

                    except Exception as e:
                        logging.exception(e)
                        user_level_discount = None

                    result = select_incompatible_price_services(
                        cursor,
                        panel['db'],
                        provider_db,
                        provider_id['provider_id'],
                        custom_rates,
                        discount,
                        user_level_discount,
                        RATE_FORMAT
                    )

                    if result:
                        unsynchronized_services_flag = True
                        for service in result:
                            log_record = prepare_logs_data(panel['id'], provider_id['provider_id'], service)
                            logs_data.append(log_record)

                        if insert_sync_tasks:
                            insert_to_service_sync_queue(cursor, result)
                            connection.commit()

            if unsynchronized_services_flag:
                logging.info(panel['site'])

            if logs_data:
                insert_to_error_logs(cursor, logs_data)
                connection.commit()
    except Exception as e:
        logging.exception(e)
    finally:
        connection.close()


def run(insert_sync_tasks: bool = False) -> None:
    start_time = time.time()
    main(insert_sync_tasks)
    logging.info(f'Script executed for {time.time() - start_time} seconds.')

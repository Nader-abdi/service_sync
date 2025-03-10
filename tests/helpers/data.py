import hashlib
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Generator

from mysql.connector.abstracts import MySQLConnectionAbstract
from pp_python_libs import crypto

from components.models import CustomRate
from components.service_sync_checker.services_data_sync_checker import CRYPTO_CONFIG
from tests.helpers.dump import load_dump

INSERT_PROJECT_QUERY = """
INSERT INTO `project` (`id`, `code`, `cid`, `site`, `name`, `subdomain`, `skype`, `expired`, `date`, `act`, `hide`, `child_panel`, `provider_id`, `folder`, `folder_content`, `theme_custom`, `theme_default`, `list_styles`, `list_scripts`, `ssl`, `theme_path`, `assets_updated_at`, `rtl`, `utc`, `db`, `db_archived`, `apikey_hash`, `plan`, `tariff`, `last_count`, `current_count`, `forecast_count`, `paypal`, `type`, `lang`, `language_id`, `currency`, `seo`, `comments`, `mentions`, `mentions_wo_hashtag`, `mentions_custom`, `mentions_hashtag`, `mentions_follower`, `mentions_likes`, `seo_package`, `writing`, `drip_feed`, `userpass`, `validation`, `start_count`, `getstatus`, `custom`, `custom_header`, `custom_footer`, `seo_title`, `seo_desc`, `seo_key`, `package`, `captcha`, `logo`, `favicon`, `public_service_list`, `ticket_system`, `registration_page`, `terms_checkbox`, `skype_field`, `name_fields`, `name_modal`, `service_description`, `service_categories`, `last_payment`, `ticket_per_user`, `auto_order`, `currency_format`, `currency_code`, `tasks`, `custom_header_last`, `custom_footer_last`, `hash_method`, `notification_email`, `forgot_password`)
VALUES (%(id)s, %(code)s, %(cid)s, %(site)s, %(name)s, %(subdomain)s, %(skype)s, %(expired)s, %(date)s, %(act)s, %(hide)s, %(child_panel)s, %(provider_id)s, %(folder)s, %(folder_content)s, %(theme_custom)s, %(theme_default)s, %(list_styles)s, %(list_scripts)s, %(ssl)s, %(theme_path)s, %(assets_updated_at)s, %(rtl)s, %(utc)s, %(db)s, %(db_archived)s, %(apikey_hash)s, %(plan)s, %(tariff)s, %(last_count)s, %(current_count)s, %(forecast_count)s, %(paypal)s, %(type)s, %(lang)s, %(language_id)s, %(currency)s, %(seo)s, %(comments)s, %(mentions)s, %(mentions_wo_hashtag)s, %(mentions_custom)s, %(mentions_hashtag)s, %(mentions_follower)s, %(mentions_likes)s, %(seo_package)s, %(writing)s, %(drip_feed)s, %(userpass)s, %(validation)s, %(start_count)s, %(getstatus)s, %(custom)s, %(custom_header)s, %(custom_footer)s, %(seo_title)s, %(seo_desc)s, %(seo_key)s, %(package)s, %(captcha)s, %(logo)s, %(favicon)s, %(public_service_list)s, %(ticket_system)s, %(registration_page)s, %(terms_checkbox)s, %(skype_field)s, %(name_fields)s, %(name_modal)s, %(service_description)s, %(service_categories)s, %(last_payment)s, %(ticket_per_user)s, %(auto_order)s, %(currency_format)s, %(currency_code)s, %(tasks)s, %(custom_header_last)s, %(custom_footer_last)s, %(hash_method)s, %(notification_email)s, %(forgot_password)s)
"""

INSERT_ADDITIONAL_SERVICES_QUERY = """
INSERT INTO `additional_services` (`provider_id`, `res`, `name`, `panel_id`, `apihelp`, `content`, `name_script`, `currency`, `type`, `status`, `search`, `username`, `password`, `skype`, `type_name`, `sc`, `callback`, `refill`, `cancel`, `auto_services`, `auto_order`, `processing`, `show_id`, `input_type`, `provider_authkeys_field`, `proxy`, `string_type`, `string_name`, `params`, `services_params`, `getstatus_params`, `getstatus_mass_params`, `balance_params`, `type_services`, `date`, `send_method`, `service_auto_min`, `service_auto_max`, `provider_rate`, `service_view`, `service_options`, `import`, `service_description`, `service_auto_update_rate`, `service_auto_rate`, `service_auto_status`, `subscriptions`, `hash_id`)
VALUES (%(provider_id)s, %(res)s, %(name)s, %(panel_id)s, %(apihelp)s, %(content)s, %(name_script)s, %(currency)s, %(type)s, %(status)s, %(search)s, %(username)s, %(password)s, %(skype)s, %(type_name)s, %(sc)s, %(callback)s, %(refill)s, %(cancel)s, %(auto_services)s, %(auto_order)s, %(processing)s, %(show_id)s, %(input_type)s, %(provider_authkeys_field)s, %(proxy)s, %(string_type)s, %(string_name)s, %(params)s, %(services_params)s, %(getstatus_params)s, %(getstatus_mass_params)s, %(balance_params)s, %(type_services)s, %(date)s, %(send_method)s, %(service_auto_min)s, %(service_auto_max)s, %(provider_rate)s, %(service_view)s, %(service_options)s, %(import)s, %(service_description)s, %(service_auto_update_rate)s, %(service_auto_rate)s, %(service_auto_status)s, %(subscriptions)s, %(hash_id)s)
"""

INSERT_USER_SERVICES = """
INSERT INTO `user_services` (`id`, `pid`, `panel_id`, `aid`, `provider_id`, `provider_user_id`, `passwd_hash`, `apikey_hash`, `login_hash`, `alias`)
VALUES (%(id)s, %(pid)s, %(panel_id)s, %(aid)s, %(provider_id)s, %(provider_user_id)s, %(passwd_hash)s, %(apikey_hash)s, %(login_hash)s, %(alias)s)
"""


@contextmanager
def create_panel(
        panel_id: int,
        panel_db: str,
        connection: MySQLConnectionAbstract,
        attributes: dict[str, Any],
) -> Generator[dict[str, dict[str, Any]], None, None]:
    cur = connection.cursor(dictionary=True)
    site = f'test-panel-{panel_id}.test'
    project_attributes = {
        'id': panel_id,
        'code': hashlib.md5(str(panel_id).encode()).hexdigest()[:5],
        'cid': 1,
        'site': site,
        'name': site,
        'subdomain': 0,
        'userpass': 0,
        'custom_header_last': '',
        'custom_footer_last': '',
        'skype': '',
        'expired': 2000000000,
        'date': 1520000000,
        'act': 1,
        'hide': 0,
        'child_panel': 0,
        'provider_id': 0,
        'folder': '',
        'folder_content': '',
        'panel_theme_id': 1,
        'theme_custom': '',
        'theme_default': '',
        'list_styles': '',
        'list_scripts': '',
        'ssl': 0,
        'theme_path': '',
        'assets_updated_at': 0,
        'rtl': 0,
        'utc': 0,
        'db': panel_db,
        'db_archived': '',
        'apikey_hash': None,
        'orders': 0,
        'plan': 1,
        'tariff': 0,
        'last_count': 0,
        'current_count': 0,
        'forecast_count': 0,
        'paypal': 0,
        'type': 0,
        'lang': 'en',
        'language_id': 0,
        'currency': 1,
        'seo': 1,
        'comments': 1,
        'mentions': 1,
        'mentions_wo_hashtag': 1,
        'mentions_custom': 0,
        'mentions_hashtag': 1,
        'mentions_follower': 1,
        'mentions_likes': 1,
        'seo_package': 1,
        'writing': 0,
        'validation': 0,
        'start_count': 1,
        'getstatus': 0,
        'custom': 1,
        'custom_header': '',
        'custom_footer': '',
        'hash_method': 0,
        'seo_title': '',
        'seo_desc': '',
        'seo_key': '',
        'package': 0,
        'captcha': 0,
        'logo': '',
        'favicon': '',
        'public_service_list': 0,
        'ticket_system': 1,
        'registration_page': 1,
        'terms_checkbox': 1,
        'skype_field': 1,
        'service_description': 0,
        'service_categories': 0,
        'last_payment': 0,
        'ticket_per_user': 1,
        'auto_order': 1,
        'drip_feed': 0,
        'currency_format': 0,
        'currency_code': 'USD',
        'tasks': 1,
        'name_fields': 1,
        'name_modal': 0,
        'notification_email': 'panel.test@example.com',
        'forgot_password': 1,
        'no_invoice': 0,
        'js_error_tracking': 0,
        'no_referral': 0,
        'paypal_fraud_settings': '{"accept_high": 0, "accept_critical": 0}',
        'refiller': 1,
        'whois_lookup': None,
        'nameservers': None,
        'dns_checked_at': None,
        'dns_status': None,
        'affiliate_minimum_payout': 1,
        'affiliate_commission_rate': 1,
        'affiliate_approve_payouts': 0,
        'affiliate_system': 0,
        'users': 1,
        'languages_for_child_panel': None,
        'export_custom_variables': 1,
    }
    project_attributes = project_attributes | attributes
    provider_attributes = {
        'name': site,
        'provider_id': project_attributes['id'],
        'panel_id': project_attributes['id'],
        'res': project_attributes['id'],
        'name_script': 'perfectpanel',
        'apihelp': f'http://{project_attributes["site"]}/api',
        'content': '',
        'type': 1,
        'status': 1,
        'search': 0,
        'username': '',
        'password': '',
        'skype': '',
        'type_name': '',
        'sc': 1,
        'callback': 0,
        'auto_services': 0,
        'auto_order': 1,
        'processing': 1,
        'show_id': 1,
        'input_type': 0,
        'proxy': '',
        'string_type': 0,
        'string_name': 1,
        'date': '1972-01-01 00:00:00',
        'service_auto_rate': 1,
        'service_auto_status': 1,
        'service_auto_update_rate': 1,
        'service_description': 1,
        'subscriptions': 1,
        'service_view': 1,
        'service_auto_min': 1,
        'service_auto_max': 1,
        'currency': project_attributes['currency_code'],
        'import': 1,
        'provider_authkeys_field': 0,
        'refill': 1,
        'cancel': 1,
        'params': '',
        'services_params': '',
        'getstatus_params': '',
        'getstatus_mass_params': '',
        'balance_params': '',
        'type_services': 0,
        'send_method': 1,
        'provider_rate': 1,
        'service_options': '[]',
        'hash_id': hashlib.md5(str(panel_id).encode()).hexdigest()[:5],
    }
    cur.execute(f'CREATE DATABASE IF NOT EXISTS {panel_db};')
    cur.execute(
        INSERT_PROJECT_QUERY,
        params=project_attributes,
    )
    cur.execute(
        INSERT_ADDITIONAL_SERVICES_QUERY,
        params=provider_attributes,
    )
    connection.commit()
    load_dump('tests/data/panel_template.sql', panel_db)
    yield {
        'panel': project_attributes,
        'provider': provider_attributes,
    }
    cur.execute(f'DROP DATABASE IF EXISTS {panel_db};')
    connection.commit()


def create_service(
        panel_db: str,
        connection,
        attributes: dict[str, Any] | None = None,
):
    if attributes is None:
        attributes = {}

    service_attributes = {
        'id': 1,
        'reid': '',
        'params': '',
        'type': 0,
        'res': 0,
        'mode': 1,
        'refill': 1,
        'drip_feed': 0,
        'cancel': 0,
        'name': '',
        'desc': '',
        'price': 5.55,
        'overflow': 5,
        'increment': 25,
        'minprice': 0,
        'date': 0,
        'act': 1,
        'units': '',
        'min': 1,
        'max': 1000,
        'position': 1,
        'validation': 0,
        'start_count': 0,
        'link_type': 0,
        'drip_feed_orders': 0,
        'provider_id': 1,
        'provider_service_id': 2,
        'provider_rate': 1,
        'last_count': 0,
        'current_count': 0,
        'provider_rate_converted': None,
        'provider_min': 1,
        'provider_max': 1000,
        'auto_min': 0,
        'auto_max': 0,
        'auto_rate': 1,
        'auto_status': 0,
        'auto_rate_fixed': 0,
        'auto_rate_percent': 0,
        'provider_notify': 0,
        'deleted': 0,
        'refiller': 1,
        'seo': 1,
        'refiller_expiry_day': 1000,
        'refiller_provider_service_id': 1,
        'refiller_provider_service_params': 1,
        'refiller_type': 3,
        'fake_subscription': None,
        'ts_updated_at': datetime.now(),
        'cid': 1,
        'start_type': 0,
    }

    service_attributes = service_attributes | attributes

    cur = connection.cursor(dictionary=True)
    insert_query = f"""
    INSERT INTO {panel_db}.`services` (`id`, `reid`, `params`, `type`, `res`, `mode`, `refill`, `cancel`, `drip_feed`, `name`, `desc`, `price`, `overflow`, `increment`, `minprice`, `date`, `ts_updated_at`, `act`, `units`, `min`, `max`, `position`, `cid`, `validation`, `start_count`, `start_type`, `link_type`, `drip_feed_orders`, `provider_id`, `provider_service_id`, `provider_rate`, `provider_rate_converted`, `provider_min`, `provider_max`, `auto_min`, `auto_max`, `auto_rate`, `auto_status`, `auto_rate_fixed`, `auto_rate_percent`, `provider_notify`, `deleted`, `refiller`, `refiller_expiry_day`, `refiller_provider_service_id`, `refiller_type`, `fake_subscription`)
    VALUES (%(id)s, %(reid)s, %(params)s, %(type)s, %(res)s, %(mode)s, %(refill)s, %(cancel)s, %(drip_feed)s, %(name)s, %(desc)s, %(price)s, %(overflow)s, %(increment)s, %(minprice)s, %(date)s, %(ts_updated_at)s, %(act)s, %(units)s, %(min)s, %(max)s, %(position)s, %(cid)s, %(validation)s, %(start_count)s, %(start_type)s, %(link_type)s, %(drip_feed_orders)s, %(provider_id)s, %(provider_service_id)s, %(provider_rate)s, %(provider_rate_converted)s, %(provider_min)s, %(provider_max)s, %(auto_min)s, %(auto_max)s, %(auto_rate)s, %(auto_status)s, %(auto_rate_fixed)s, %(auto_rate_percent)s, %(provider_notify)s, %(deleted)s, %(refiller)s, %(refiller_expiry_day)s, %(refiller_provider_service_id)s, %(refiller_type)s, %(fake_subscription)s)
    """
    cur.execute(insert_query, service_attributes)
    connection.commit()


def create_user(
        panel_db: str,
        connection: MySQLConnectionAbstract,
        attributes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if attributes is None:
        attributes = {}

    user_attributes = {
        'id': 1,
        'login': 'panel2.test.user',
        'email': 'panel2@example.com',
        'referrer_id': None,
        'key': '',
        'hash_method': 6,
        'password_salt': '',
        'hash': '',
        'hash_expiry_at': None,
        'auth_key': '',
        'balance': 100,
        'spent': 100,
        'date': 1648028562,
        'lastlogin': 1736837223,
        'lastip': '1.1.1.1',
        'apikey_hash': '0b81a14bfe7396f87cb25d4c8deda7102579b3726a4d7ba58f97c34a93b17bd9',
        'apikey_alert': 0,
        'is_generated_apikey': 1,
        'apikey_generate_attempt': 1,
        'ref_key': 'padui',
        'status': 0,
        'terms': 0,
        'timezone': 10800,
        'lang': 'en',
        'options': '',
        'currency': 'USD',
        'services': None,
        'subscription': 0,
        'drip_feed': 0,
        'ticket': 0,
        'custom_rates': None,
        'new_payment_status': 1,
        'referral_status': 43,
        'orders_check_counter': 0,
        'block_before': 2,
        'confirmed': 0,
        'confirm_email': 0,
        'two_fa': 0,
        'two_fa_generated_at': 0,
        'two_fa_generate_blocked': 0,
        'resend_email_at': 0,
        'change_email_at': 0,
        'has_refill_task': 0,
        'cpf': None,
        'orders_count': 0,
        'discount': 0,
        'apikey_updated_at': 1734350626,
        'apikey_used_at': 1741266469,
        'apikey_used_ip': '1.1.1.1',
        'new_apikey': 1,
        'apikey_hash_backup': None,
        'malicious_reason': None,
    }

    user_attributes.update(attributes)

    cur = connection.cursor(dictionary=True)
    insert_query = f"""
    INSERT INTO {panel_db}.`users` (`id`, `login`, `email`, `referrer_id`, `key`, `hash_method`, `password_salt`, `hash`, `hash_expiry_at`, `auth_key`, `balance`, `spent`, `date`, `lastlogin`, `lastip`, `apikey_hash`, `apikey_alert`, `is_generated_apikey`, `apikey_generate_attempt`, `ref_key`, `status`, `terms`, `timezone`, `lang`, `options`, `currency`, `services`, `subscription`, `drip_feed`, `ticket`, `custom_rates`, `new_payment_status`, `referral_status`, `orders_check_counter`, `block_before`, `confirmed`, `confirm_email`, `two_fa`, `two_fa_generated_at`, `two_fa_generate_blocked`, `resend_email_at`, `change_email_at`, `has_refill_task`, `cpf`, `orders_count`, `discount`, `apikey_updated_at`, `apikey_used_at`, `apikey_used_ip`, `new_apikey`, `apikey_hash_backup`, `malicious_reason`)
    VALUES (%(id)s, %(login)s, %(email)s, %(referrer_id)s, %(key)s, %(hash_method)s, %(password_salt)s, %(hash)s, %(hash_expiry_at)s, %(auth_key)s, %(balance)s, %(spent)s, %(date)s, %(lastlogin)s, %(lastip)s, %(apikey_hash)s, %(apikey_alert)s, %(is_generated_apikey)s, %(apikey_generate_attempt)s, %(ref_key)s, %(status)s, %(terms)s, %(timezone)s, %(lang)s, %(options)s, %(currency)s, %(services)s, %(subscription)s, %(drip_feed)s, %(ticket)s, %(custom_rates)s, %(new_payment_status)s, %(referral_status)s, %(orders_check_counter)s, %(block_before)s, %(confirmed)s, %(confirm_email)s, %(two_fa)s, %(two_fa_generated_at)s, %(two_fa_generate_blocked)s, %(resend_email_at)s, %(change_email_at)s, %(has_refill_task)s, %(cpf)s, %(orders_count)s, %(discount)s, %(apikey_updated_at)s, %(apikey_used_at)s, %(apikey_used_ip)s, %(new_apikey)s, %(apikey_hash_backup)s, %(malicious_reason)s)
    """
    cur.execute(insert_query, user_attributes)
    connection.commit()
    return user_attributes


def connect_panel_as_provider(
        panel_id: int,
        provider_id: int,
        user: dict[str, Any],
        connection: MySQLConnectionAbstract,
) -> None:
    user_service_attributes = {
        'id': 1,
        'pid': 1,
        'panel_id': panel_id,
        'aid': provider_id,
        'provider_id': provider_id,
        'provider_user_id': user['id'],
        'passwd_hash': '',
        'apikey_hash': '',
        'login_hash': crypto.encrypt_key(user['apikey_hash'], panel_id, provider_id, CRYPTO_CONFIG),
        'alias': '',
    }

    cur = connection.cursor(dictionary=True)
    cur.execute(INSERT_USER_SERVICES, user_service_attributes)
    connection.commit()


def set_panel_user_custom_rates(
        panel: dict[str, Any],
        user_id: int,
        service_id: int,
        custom_rate: CustomRate,
        connection: MySQLConnectionAbstract,
):
    query = f"""
    INSERT INTO {panel["db"]}.user_prices (`uid`, `sid`, `price`, `percent`) VALUES
    (%(user_id)s, %(service_id)s, %(price)s, %(percent)s)
    """

    cur = connection.cursor(dictionary=True)
    cur.execute(
        query,
        {
            'user_id': user_id,
            'service_id': service_id,
            'price': custom_rate.price,
            'percent': custom_rate.percent
        }
    )
    connection.commit()

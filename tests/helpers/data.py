import hashlib
import time
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Generator

from pp_python_libs import crypto
from sqlalchemy import text, Connection

from components.models.panel.user_price import CustomRate
from components.models.panel import UserLevel, Service, Category
from components.enums import PanelModulesStatus, PanelDefaultModules
from components.models.panels import PanelServicesRelation, Panel, AdditionalServices
from config import CRYPTO_CONFIG
from tests.helpers.dump import load_dump

INSERT_PROJECT_QUERY = """
INSERT INTO `project` (`id`, `code`, `cid`, `site`, `name`, `subdomain`, `skype`, `expired`, `date`, `act`, `hide`, `child_panel`, `provider_id`, `folder`, `folder_content`, `theme_custom`, `theme_default`, `list_styles`, `list_scripts`, `ssl`, `theme_path`, `assets_updated_at`, `rtl`, `utc`, `db`, `db_archived`, `apikey_hash`, `plan`, `tariff`, `last_count`, `current_count`, `forecast_count`, `paypal`, `type`, `lang`, `language_id`, `currency`, `seo`, `comments`, `mentions`, `mentions_wo_hashtag`, `mentions_custom`, `mentions_hashtag`, `mentions_follower`, `mentions_likes`, `seo_package`, `writing`, `drip_feed`, `userpass`, `validation`, `start_count`, `getstatus`, `custom`, `custom_header`, `custom_footer`, `seo_title`, `seo_desc`, `seo_key`, `package`, `captcha`, `logo`, `favicon`, `public_service_list`, `ticket_system`, `registration_page`, `terms_checkbox`, `skype_field`, `name_fields`, `name_modal`, `service_description`, `service_categories`, `last_payment`, `ticket_per_user`, `auto_order`, `currency_format`, `currency_code`, `tasks`, `custom_header_last`, `custom_footer_last`, `hash_method`, `notification_email`, `forgot_password`)
VALUES (:id, :code, :cid, :site, :name, :subdomain, :skype, :expired, :date, :act, :hide, :child_panel, :provider_id, :folder, :folder_content, :theme_custom, :theme_default, :list_styles, :list_scripts, :ssl, :theme_path, :assets_updated_at, :rtl, :utc, :db, :db_archived, :apikey_hash, :plan, :tariff, :last_count, :current_count, :forecast_count, :paypal, :type, :lang, :language_id, :currency, :seo, :comments, :mentions, :mentions_wo_hashtag, :mentions_custom, :mentions_hashtag, :mentions_follower, :mentions_likes, :seo_package, :writing, :drip_feed, :userpass, :validation, :start_count, :getstatus, :custom, :custom_header, :custom_footer, :seo_title, :seo_desc, :seo_key, :package, :captcha, :logo, :favicon, :public_service_list, :ticket_system, :registration_page, :terms_checkbox, :skype_field, :name_fields, :name_modal, :service_description, :service_categories, :last_payment, :ticket_per_user, :auto_order, :currency_format, :currency_code, :tasks, :custom_header_last, :custom_footer_last, :hash_method, :notification_email, :forgot_password)
"""

INSERT_ADDITIONAL_SERVICES_QUERY = """
INSERT INTO `additional_services` (`provider_id`, `res`, `name`, `panel_id`, `apihelp`, `content`, `name_script`, `currency`, `type`, `status`, `search`, `username`, `password`, `skype`, `type_name`, `sc`, `callback`, `refill`, `cancel`, `auto_services`, `auto_order`, `processing`, `show_id`, `input_type`, `provider_authkeys_field`, `proxy`, `string_type`, `string_name`, `params`, `services_params`, `getstatus_params`, `getstatus_mass_params`, `balance_params`, `type_services`, `date`, `send_method`, `service_auto_min`, `service_auto_max`, `provider_rate`, `service_view`, `service_options`, `import`, `service_description`, `service_auto_update_rate`, `service_auto_rate`, `service_auto_status`, `subscriptions`, `hash_id`)
VALUES (:provider_id, :res, :name, :panel_id, :apihelp, :content, :name_script, :currency, :type, :status, :search, :username, :password, :skype, :type_name, :sc, :callback, :refill, :cancel, :auto_services, :auto_order, :processing, :show_id, :input_type, :provider_authkeys_field, :proxy, :string_type, :string_name, :params, :services_params, :getstatus_params, :getstatus_mass_params, :balance_params, :type_services, :date, :send_method, :service_auto_min, :service_auto_max, :provider_rate, :service_view, :service_options, :import, :service_description, :service_auto_update_rate, :service_auto_rate, :service_auto_status, :subscriptions, :hash_id)
"""

INSERT_USER_SERVICES = """
INSERT INTO `user_services` (`pid`, `panel_id`, `aid`, `provider_id`, `provider_user_id`, `passwd_hash`, `apikey_hash`, `login_hash`, `alias`)
VALUES (:pid, :panel_id, :aid, :provider_id, :provider_user_id, :passwd_hash, :apikey_hash, :login_hash, :alias)
"""


@contextmanager
def create_and_destroy_panel(
        panel_id: int,
        panel_db: str,
        connection: Connection,
        attributes: dict[str, Any],
) -> Generator[Panel, None, None]:
    """
    Context manager to create and destroy a panel for testing purposes.
    """
    try:
        panel = create_panel(panel_id, panel_db, connection, attributes)
        yield panel
    finally:
        connection.execute(text(f'DROP DATABASE IF EXISTS {panel_db};'))
        connection.commit()


def create_panel(
        panel_id: int,
        panel_db: str,
        connection: Connection,
        attributes: dict[str, Any],
) -> Panel:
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
        'service_auto_rate_format': 2,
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
    connection.execute(text(f'CREATE DATABASE IF NOT EXISTS {panel_db};'))
    connection.execute(
        text(INSERT_PROJECT_QUERY),
        project_attributes,
    )
    load_dump('tests/data/panel_template.sql', panel_db)
    return Panel.model_validate(project_attributes)


def create_internal_provider(
        panel: Panel,
        connection: Connection,
) -> AdditionalServices:
    provider_attributes = {
        'name': panel.site,
        'provider_id': panel.id,
        'panel_id': panel.id,
        'res': panel.id,
        'name_script': 'perfectpanel',
        'apihelp': f'http://{panel.site}/api',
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
        'currency': panel.currency_code,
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
        'hash_id': hashlib.md5(str(panel.id).encode()).hexdigest()[:5],
    }
    connection.execute(
        text(INSERT_ADDITIONAL_SERVICES_QUERY),
        provider_attributes,
    )
    connection.commit()
    return AdditionalServices.model_validate(provider_attributes)


def create_category(
        panel_db: str,
        connection: Connection,
        attributes: dict[str, Any] | None = None,
) -> Category:
    if attributes is None:
        attributes = {}

    category_attributes = {
        'id': 1,
        'name': 'Default Category',
        'position': 1,
        'act': 1,
        'deleted': 0,
    }

    category_attributes.update(attributes)

    insert_query = f"""
        INSERT INTO {panel_db}.`category` (`id`, `name`, `position`, `act`, `deleted`)
        VALUES (:id, :name, :position, :act, :deleted)
        """
    connection.execute(text(insert_query), category_attributes)
    connection.commit()

    inserted = connection.execute(
        text(f"SELECT * FROM {panel_db}.`category` WHERE id = :id"),
        {'id': category_attributes['id']},
    ).mappings().one()
    connection.commit()
    return Category.model_validate(inserted)


def create_service(
        panel_db: str,
        connection: Connection,
        attributes: dict[str, Any] | None = None,
) -> Service:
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
        'provider_rate_converted': None,
        'provider_min': 1,
        'provider_max': 1000,
        'provider_increment': 1,
        'auto_min': 0,
        'auto_max': 0,
        'auto_rate': 1,
        'auto_status': 0,
        'auto_cancel': 0,
        'auto_refill': 0,
        'auto_rate_fixed': None,
        'auto_rate_percent': None,
        'provider_notify': 0,
        'deleted': 0,
        'refiller': 1,
        'refiller_expiry_day': 1000,
        'refiller_provider_service_id': 1,
        'refiller_provider_service_params': 1,
        'refiller_type': 3,
        'fake_subscription': None,
        'ts_updated_at': datetime.now(),
        'cid': 1,
        'start_type': 0,
        'hidden_for_users': 0,
    }

    service_attributes = service_attributes | attributes

    insert_query = f"""
    INSERT INTO {panel_db}.`services` ({", ".join(f'`{field}`' for field in service_attributes.keys())})
    VALUES ({", ".join(f':{field}' for field in service_attributes.keys())})
    """
    connection.execute(text(insert_query), service_attributes)
    connection.commit()

    inserted = connection.execute(
        text(f"SELECT * FROM {panel_db}.`services` WHERE id = :id"),
        {'id': service_attributes['id']},
    ).mappings().one()
    connection.commit()
    return Service.model_validate(inserted)


def create_user(
        panel_db: str,
        connection: Connection,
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
        'allow_hidden_services': 0,
    }

    user_attributes.update(attributes)

    insert_query = f"""
    INSERT INTO {panel_db}.`users` (`id`, `login`, `email`, `referrer_id`, `key`, `hash_method`, `password_salt`, `hash`, `hash_expiry_at`, `auth_key`, `balance`, `spent`, `date`, `lastlogin`, `lastip`, `apikey_hash`, `apikey_alert`, `is_generated_apikey`, `apikey_generate_attempt`, `ref_key`, `status`, `terms`, `timezone`, `lang`, `options`, `currency`, `services`, `subscription`, `drip_feed`, `ticket`, `custom_rates`, `new_payment_status`, `referral_status`, `orders_check_counter`, `block_before`, `confirmed`, `confirm_email`, `two_fa`, `two_fa_generated_at`, `two_fa_generate_blocked`, `resend_email_at`, `change_email_at`, `has_refill_task`, `cpf`, `orders_count`, `discount`, `apikey_updated_at`, `apikey_used_at`, `apikey_used_ip`, `new_apikey`, `apikey_hash_backup`, `malicious_reason`, `allow_hidden_services`)
    VALUES (:id, :login, :email, :referrer_id, :key, :hash_method, :password_salt, :hash, :hash_expiry_at, :auth_key, :balance, :spent, :date, :lastlogin, :lastip, :apikey_hash, :apikey_alert, :is_generated_apikey, :apikey_generate_attempt, :ref_key, :status, :terms, :timezone, :lang, :options, :currency, :services, :subscription, :drip_feed, :ticket, :custom_rates, :new_payment_status, :referral_status, :orders_check_counter, :block_before, :confirmed, :confirm_email, :two_fa, :two_fa_generated_at, :two_fa_generate_blocked, :resend_email_at, :change_email_at, :has_refill_task, :cpf, :orders_count, :discount, :apikey_updated_at, :apikey_used_at, :apikey_used_ip, :new_apikey, :apikey_hash_backup, :malicious_reason, :allow_hidden_services)
    """
    connection.execute(text(insert_query), user_attributes)
    connection.commit()
    return user_attributes


def connect_panel_as_provider(
        panel_id: int,
        provider_id: int,
        user: dict[str, Any],
        connection: Connection,
) -> None:
    user_service_attributes = {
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

    connection.execute(text(INSERT_USER_SERVICES), user_service_attributes)
    connection.commit()


def set_panel_user_custom_rates(
        panel: Panel,
        user_id: int,
        service_id: int,
        custom_rate: CustomRate,
        connection: Connection,
) -> None:
    query = f"""
    INSERT INTO {panel.db}.user_prices (`uid`, `sid`, `price`, `percent`) VALUES
    (:user_id, :service_id, :price, :percent)
    """

    connection.execute(
        text(query),
        {
            'user_id': user_id,
            'service_id': service_id,
            'price': custom_rate.price,
            'percent': custom_rate.percent,
        }
    )
    connection.commit()


def create_user_levels(
        panel: Panel,
        levels: list[UserLevel],
        connection: Connection,
) -> None:
    query = f"""
    INSERT INTO {panel.db}.user_levels (`id`, `total_spent`, `discount`, `is_default`, `created_at`, `updated_at`) VALUES
    (:id, :total_spent, :discount, :is_default, :created_at, :updated_at)
    """

    connection.execute(
        text(query),
        [
            {
                'id': level.id,
                'total_spent': level.total_spent,
                'discount': level.discount,
                'is_default': 0,
                'created_at': int(time.time()),
                'updated_at': int(time.time()),
            }
            for level in levels
        ]
    )
    query = "INSERT INTO panel_modules (id, panel_id, module_id, status) VALUES (:id, :panel_id, :module_id, :status);"
    connection.execute(
        text(query),
        {
            'id': 1,
            'panel_id': panel.id,
            'module_id': PanelDefaultModules.USER_LEVEL_SYSTEM,
            'status': PanelModulesStatus.ENABLED,
        }
    )
    connection.commit()


def save_relation(
        relation: PanelServicesRelation,
        connection: Connection,
) -> None:
    params = relation.model_dump(exclude={'id'})
    connection.execute(
        text(
            f"INSERT INTO panel_services_relations ({', '.join(params.keys())}) "
            f"VALUES ({', '.join([':' + field for field in params.keys()])});"
        ),
        params,
    )
    connection.commit()

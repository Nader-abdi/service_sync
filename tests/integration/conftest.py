from typing import Any

import pytest

from decimal import Decimal

from sqlalchemy import text

from components.db.mysql import get_db_engine
from components.db.postgresql import get_postgresql_db_engine
from config import config
from config.models import DBConfigMySQL, DBConfigPostgres
from tests.helpers.data import (
    create_and_destroy_panel,
    create_service,
    create_user,
    connect_panel_as_provider,
    create_internal_provider, create_category,
)
from tests.helpers.dump import load_dump, load_dump_postgresql

config['db'][0]['database'] = 'test_panels'
config['db_activity'][0]['database'] = 'test_panels'
config['db_postgres'][0]['database'] = 'test_panels'
config['master_key'] = 'e5c1f2f2661f0ef442dbbcb893de1d75'


@pytest.fixture(scope='session')
def engine_base():
    db_config = DBConfigMySQL.model_validate(config['db'][0])
    db_config.database = None
    engine = get_db_engine(db_config)
    yield engine
    engine.dispose()


@pytest.fixture(scope='session')
def engine_base_postgres():
    db_config = DBConfigPostgres.model_validate(config['db_postgres'][0])
    db_config.database = None
    engine = get_postgresql_db_engine(db_config)
    yield engine
    engine.dispose()


@pytest.fixture
def db_test(engine_base):
    with engine_base.connect() as con:
        try:
            con.execute(text(f'CREATE DATABASE {config["db"][0]["database"]};'))
            con.execute(text(f'CREATE DATABASE panel__test_panel;'))
            con.execute(text(f'CREATE DATABASE panel__panel_1;'))
            con.execute(text(f'CREATE DATABASE panel__panel_2;'))
            con.commit()
            yield
        finally:
            con.execute(text(f'DROP DATABASE IF EXISTS {config["db"][0]["database"]}'))
            con.execute(text(f'DROP DATABASE IF EXISTS panel__test_panel'))
            con.execute(text(f'DROP DATABASE IF EXISTS panel__panel_1;'))
            con.execute(text(f'DROP DATABASE IF EXISTS panel__panel_2;'))
            con.close()


@pytest.fixture
def db_test_postgresql(engine_base_postgres):
    with engine_base_postgres.connect() as con:
        try:
            con.execution_options(isolation_level='AUTOCOMMIT')
            con.execute(text(f'CREATE DATABASE {config["db_postgres"][0]["database"]};'))
            yield
        finally:
            con.execute(text(f'DROP DATABASE IF EXISTS {config["db_postgres"][0]["database"]}'))

@pytest.fixture()
def panel_user_levels_discount_data(service_sync_checker_initial):
    load_dump('tests/data/panel_user_levels_data.sql', 'panel__test_panel')


@pytest.fixture
def db_ddl(db_test):
    load_dump('tests/data/panels_ddl.sql', 'test_panels')


@pytest.fixture
def db_ddl_postgresql(db_test_postgresql, engine_base_postgres):
    load_dump_postgresql('tests/data/panels_ddl_postgresql.sql', 'test_panels')


@pytest.fixture
def panel__panel_1(db_ddl, connection):
    with create_and_destroy_panel(
            panel_id=1,
            panel_db='panel__panel_1',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel__panel_3(db_ddl, connection):
    with create_and_destroy_panel(
            panel_id=3,
            panel_db='panel__panel_3',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel__panel_1_provider(panel__panel_1, connection):
    provider = create_internal_provider(panel__panel_1, connection)
    return provider


@pytest.fixture
def panel_2_as_user_of_panel_1(
        panel__panel_1,
        panel__panel_2,
        connection
) -> dict[str, Any]:
    user = create_user(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 1,
            'login': 'panel2.test.user',
            'email': 'panel2@example.com',
            'apikey_hash': '0b81a14bfe7396f87cb25d4c8deda7102579b3726a4d7ba58f97c34a93b17bd9',
            'spent': 100,
            'balance': 100,
            'currency': 'USD',
        }
    )
    return user


@pytest.fixture
def panel_3_as_user_of_panel_1(
        panel__panel_1,
        panel__panel_3,
        connection
) -> dict[str, Any]:
    user = create_user(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 1,
            'login': 'panel3.test.user',
            'email': 'panel3@example.com',
            'apikey_hash': '0b81a14bfe7396f87cb25d4c8deda7102579b3726a4d7ba58f97c34a93b00000',
            'spent': 100,
            'balance': 100,
            'currency': 'USD',
            'allow_hidden_services': 1,
        }
    )
    return user


@pytest.fixture
def panel_1_as_user_of_panel_2(
        panel__panel_1,
        panel__panel_2,
        connection
) -> dict[str, Any]:
    user = create_user(
        panel_db='panel__panel_2',
        connection=connection,
        attributes={
            'id': 1,
            'login': 'panel1.test.user',
            'email': 'panel1@example.com',
            'apikey_hash': '0b81a14bfe7396f87cb25d4c8deda7102579b3726a4d7ba58f97c34a93b17bd9',
            'spent': 100,
            'balance': 100,
            'currency': 'USD',
        }
    )
    return user


@pytest.fixture
def panel_1_as_provider_to_panel_2(
        panel__panel_1_provider,
        panel_2_as_user_of_panel_1,
        connection,
) -> dict[str, Any]:
    connect_panel_as_provider(2, 1, panel_2_as_user_of_panel_1, connection)
    return panel_2_as_user_of_panel_1


@pytest.fixture
def panel_1_as_provider_to_panel_3(
        panel__panel_1_provider,
        panel_3_as_user_of_panel_1,
        connection,
) -> dict[str, Any]:
    connect_panel_as_provider(3, 1, panel_3_as_user_of_panel_1, connection)
    return panel_3_as_user_of_panel_1


@pytest.fixture
def panel_2_as_provider_to_panel_1(
        panel__panel_2_provider,
        panel_1_as_user_of_panel_2,
        connection,
) -> dict[str, Any]:
    connect_panel_as_provider(1, 2, panel_1_as_user_of_panel_2, connection)
    return panel_1_as_user_of_panel_2


@pytest.fixture
def panel__panel_2(db_ddl, connection):
    with create_and_destroy_panel(
            panel_id=2,
            panel_db='panel__panel_2',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel__panel_2_provider(panel__panel_2, connection):
    provider = create_internal_provider(panel__panel_2, connection)
    return provider


@pytest.fixture
def panel_1_services(panel__panel_1, panel__panel_1_provider, connection):
    create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('333.00'),
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 0,
        }
    )
    create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 2,
            'price': Decimal('100.00'),
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 0,
        }
    )
    create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 3,
            'price': Decimal('100.00'),
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 0,
        }
    )
    create_category(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 1,
            'act': 1,
        }
    )

@pytest.fixture
def panel_2_services(
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection):
    create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('333.00'),
            'provider_rate': Decimal('333.00'),
            'provider_id': 1,
            'provider_service_id': '1',
        }
    )
    create_service(
        panel_db='panel__panel_2',
        connection=connection,
        attributes={
            'id': 2,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('90.00'),
            'provider_id': 1,
            'provider_service_id': '2',
        }
    )
    create_service(
        panel_db='panel__panel_2',
        connection=connection,
        attributes={
            'id': 3,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('95.00'),
            'provider_id': 1,
            'provider_service_id': '3',
        }
    )
    create_service(
        panel_db='panel__panel_2',
        connection=connection,
        attributes={
            'id': 4,
            'price': Decimal('333.00'),
            'provider_rate': Decimal('3333.00'),  # invalid rate
            'provider_id': 1,
            'provider_service_id': '1',
        }
    )


@pytest.fixture
def panel_1_user_prices(
        panel_1_as_provider_to_panel_2,
        connection,
):
    """
    User #1 gets 90.0 fixed rate for service #2 and 95% rate for service #3
    """
    load_dump('tests/data/panel1/panel__panel1_test_user_prices.sql', 'panel__panel_1')


@pytest.fixture()
def provider_with_services(
        db_ddl,
        panel_1_services,
        panel_2_services,
        panel_1_user_prices,
):
    pass


@pytest.fixture()
def provider_with_refill_mismatch_service(
        provider_with_services,
        panel__panel_1,
        panel__panel_2,
        connection,
):
    """
    Service 5 – valid rate, provider refill differs from panel refill (mismatch)
    """
    create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 5,
            'price': Decimal('50.00'),
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 0,
            'refill_type': 1,  # BY_PROVIDER
            'refill_days': 30,
        }
    )
    create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 5,
            'price': Decimal('50.00'),
            'provider_rate': Decimal('50.00'),
            'provider_id': 1,
            'provider_service_id': '5',
            'auto_refill': 1,
            'refill_type': 0,  # OFF — differs from provider, should be flagged
            'refill_days': None,
        }
    )


@pytest.fixture()
def service_sync_checker_initial(db_test):
    # ddl
    load_dump('tests/data/panels_ddl.sql', 'test_panels')
    load_dump('tests/data/panel_template.sql', 'panel__test_panel')

    # data
    load_dump('tests/data/panels_service_sync_checker.sql', 'test_panels')


@pytest.fixture
def connection():
    db_config = DBConfigMySQL.model_validate(config['db'][0])
    engine = get_db_engine(db_config, debug_logs=True)
    with engine.connect() as con:
        yield con
    engine.dispose()


@pytest.fixture
def connection_postgresql(db_ddl_postgresql):
    db_config = DBConfigPostgres.model_validate(config['db_postgres'][0])
    engine = get_postgresql_db_engine(db_config, debug_logs=True)
    with engine.connect() as con:
        yield con
    engine.dispose()

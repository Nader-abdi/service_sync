from typing import Any

import pytest

from decimal import Decimal

from sqlalchemy import text

from components.db.mysql import get_db_engine
from config import config
from tests.helpers.data import create_panel, create_service, create_user, connect_panel_as_provider
from tests.helpers.dump import load_dump

config['db'][0]['database'] = 'test_panels'
config['db_activity'][0]['database'] = 'test_panels'
config['master_key'] = 'e5c1f2f2661f0ef442dbbcb893de1d75'


@pytest.fixture
def engine_base():
    engine = get_db_engine(
        username=config['db'][0]['user'],
        password=config['db'][0]['password'],
        host=config['db'][0]['host'],
        port=config['db'][0]['port'],
        database=None,
    )
    yield engine
    engine.dispose()


@pytest.fixture
def db_test(engine_base):
    with engine_base.connect() as con:
        con.execute(text(f'CREATE DATABASE {config["db"][0]["database"]};'))
        con.execute(text(f'CREATE DATABASE panel__test_panel;'))
        con.execute(text(f'CREATE DATABASE panel__panel_1;'))
        con.execute(text(f'CREATE DATABASE panel__panel_2;'))
        con.commit()
        yield
        con.execute(text(f'DROP DATABASE IF EXISTS {config["db"][0]["database"]}'))
        con.execute(text(f'DROP DATABASE IF EXISTS panel__test_panel'))
        con.execute(text(f'DROP DATABASE IF EXISTS panel__panel_1;'))
        con.execute(text(f'DROP DATABASE IF EXISTS panel__panel_2;'))
        con.close()


@pytest.fixture()
def panel_user_levels_discount_data(service_sync_checker_initial):
    load_dump('tests/data/panel_user_levels_data.sql', 'panel__test_panel')


@pytest.fixture
def db_ddl(db_test):
    load_dump('tests/data/panels_ddl.sql', 'test_panels')


@pytest.fixture
def panel__test_panel(db_ddl, connection):
    with create_panel(
            panel_id=1,
            panel_db='panel__test_panel',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel__panel_1(db_ddl, connection):
    with create_panel(
            panel_id=1,
            panel_db='panel__panel_1',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel_2_as_user_of_panel_1(
        panel__panel_1,
        panel__panel_2,
        connection
) -> dict[str, Any]:
    user = create_user(
        panel_db='panel__panel_1',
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
def panel_1_as_provider_to_panel_2(
        panel_2_as_user_of_panel_1,
        connection,
) -> dict[str, Any]:
    connect_panel_as_provider(2, 1, panel_2_as_user_of_panel_1, connection)
    return panel_2_as_user_of_panel_1


@pytest.fixture
def panel__panel_2(db_ddl, connection):
    with create_panel(
            panel_id=2,
            panel_db='panel__panel_2',
            connection=connection,
            attributes={},
    ) as panel:
        yield panel


@pytest.fixture
def panel_1_services(panel__panel_1, connection):
    create_service(
        panel_db='panel__panel_1',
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
        panel_db='panel__panel_1',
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
        panel_db='panel__panel_1',
        connection=connection,
        attributes={
            'id': 3,
            'price': Decimal('100.00'),
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 0,
        }
    )

@pytest.fixture
def panel_2_services(
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection):
    create_service(
        panel_db='panel__panel_2',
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
def service_sync_checker_initial(db_test):
    # ddl
    load_dump('tests/data/panels_ddl.sql', 'test_panels')
    load_dump('tests/data/panel_template.sql', 'panel__test_panel')

    # data
    load_dump('tests/data/panels_service_sync_checker.sql', 'test_panels')


@pytest.fixture
def connection():
    engine = get_db_engine(
        username=config['db'][0]['user'],
        password=config['db'][0]['password'],
        host=config['db'][0]['host'],
        port=config['db'][0]['port'],
        database=config['db'][0]['database'],
    )
    with engine.connect() as con:
        yield con
    engine.dispose()

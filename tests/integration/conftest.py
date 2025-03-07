import mysql.connector
import pytest

from config import config
from tests.dump import load_dump

config['db'][0]['database'] = 'test_panels'
config['db_activity'][0]['database'] = 'test_panels'
config['master_key'] = 'e5c1f2f2661f0ef442dbbcb893de1d75'


def get_connection(db=None):
    db_config = config['db'][0]
    connection = mysql.connector.connect(
        host=db_config['host'],
        user=db_config['user'],
        passwd=db_config['password'],
        port=db_config['port'] if 'port' in db_config else 3306,
        database=db,
    )
    return connection


@pytest.fixture
def db_test():
    con = get_connection()
    cur = con.cursor()

    try:
        cur.execute(f'CREATE DATABASE {config["db"][0]["database"]};')
        cur.execute(f'CREATE DATABASE panel__test_panel;')
        cur.execute(f'CREATE DATABASE panel__panel_1;')
        cur.execute(f'CREATE DATABASE panel__panel_2;')
        con.commit()
        yield
    finally:
        cur.execute(f'DROP DATABASE IF EXISTS {config["db"][0]["database"]}')
        cur.execute(f'DROP DATABASE IF EXISTS panel__test_panel')
        cur.execute(f'DROP DATABASE IF EXISTS panel__panel_1;')
        cur.execute(f'DROP DATABASE IF EXISTS panel__panel_2;')
        con.close()


@pytest.fixture()
def service_sync_checker_initial(db_test):
    # ddl
    load_dump('tests/data/panels_ddl.sql', 'test_panels')
    load_dump('tests/data/panel_template.sql', 'panel__test_panel')

    # data
    load_dump('tests/data/panels_service_sync_checker.sql', 'test_panels')


@pytest.fixture()
def panel_user_levels_discount_data(service_sync_checker_initial):
    load_dump('tests/data/panel_user_levels_data.sql', 'panel__test_panel')


@pytest.fixture
def db_ddl(db_test):
    load_dump('tests/data/panels_ddl.sql', 'test_panels')
    load_dump('tests/data/panel_template.sql', 'panel__test_panel')
    load_dump('tests/data/panel_template.sql', 'panel__panel_1')
    load_dump('tests/data/panel_template.sql', 'panel__panel_2')


@pytest.fixture()
def provider_with_services(db_ddl):
    load_dump('tests/data/panels_project_data.sql', 'test_panels')
    load_dump('tests/data/panel1/panel__panel1_test_users.sql', 'panel__panel_1')
    load_dump('tests/data/panel1/panel__panel1_test_services.sql', 'panel__panel_1')
    load_dump('tests/data/panel2/panel__panel2_test_services.sql', 'panel__panel_2')
    load_dump('tests/data/panel1/panel__panel1_test_user_prices.sql', 'panel__panel_1')


@pytest.fixture()
def cursor():
    con = get_connection(db='test_panels')
    cur = con.cursor(dictionary=True)
    try:
        yield cur
    finally:
        con.close()

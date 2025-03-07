import pytest
import decimal
from components import user_levels_discount
from components.models import ServiceSyncType
from components.service_sync_checker.services_data_sync_checker import main


@pytest.mark.parametrize('users_spent, percent', [
    [0, decimal.Decimal(0)],
    [1, decimal.Decimal(0)],
    [10, decimal.Decimal(2)],
    [15, decimal.Decimal(2)],
    [100, decimal.Decimal(5)],
    [102, decimal.Decimal(5)],
    [1000, decimal.Decimal(15)],
    [10000, decimal.Decimal(15)],
])
def test_get_user_level_discount(panel_user_levels_discount_data, cursor, users_spent, percent):
    assert user_levels_discount.get_user_level_discount(
        cursor, users_spent, panel_db='panel__test_panel') == percent


@pytest.mark.parametrize('users_spent, percent', [
    [0, None],
    [1000, None],
])
def test_get_user_level_discount_no_levels(service_sync_checker_initial, cursor, users_spent, percent):
    assert user_levels_discount.get_user_level_discount(
        cursor, users_spent, panel_db='panel__test_panel') == percent


@pytest.mark.parametrize('panel_id, result', [[1, True], [2, False], [3, False]])
def test_is_levels_module_active(service_sync_checker_initial, panel_id, result, cursor):
    assert user_levels_discount.is_levels_module_active(cursor, panel_id, 'test_panels') == result


def test_service_sync_checker_run_do_insert(provider_with_services, cursor):
    """
    Service 1 – valid rate, no discount, no custom rate
    Service 2 – valid rate, custom rate with fixed price
    Service 3 – valid rate, custom rate with percentage
    Service 4 – invalid rate, no discount, no custom rate
    """

    main(insert_sync_tasks=True)

    cursor.execute("SELECT * FROM panel_service_update ORDER BY id;")
    rows = cursor.fetchall()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['service_id'] == 1
    assert rows[0]['provider_id'] == '101'
    assert rows[0]['rate'] == decimal.Decimal('333.00')
    assert rows[0]['type'] == ServiceSyncType.SERVICE_SYNC_CHECKER

    cursor.execute("SELECT * FROM panel_service_sync_errors ORDER BY id;")
    rows = cursor.fetchall()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['panel_id'] == 2
    assert rows[0]['service_id'] == 4
    assert rows[0]['provider_rate_counted'] == decimal.Decimal('333.00')
    assert rows[0]['provider_rate'] == decimal.Decimal('3333.00')


def test_service_sync_checker_run_no_insert(provider_with_services, cursor):
    main(insert_sync_tasks=False)

    cursor.execute("SELECT * FROM panel_service_update ORDER BY id;")
    rows = cursor.fetchall()

    assert len(rows) == 0

    cursor.execute("SELECT * FROM panel_service_sync_errors ORDER BY id;")
    rows = cursor.fetchall()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['panel_id'] == 2
    assert rows[0]['service_id'] == 4
    assert rows[0]['provider_rate_counted'] == decimal.Decimal('333.00')
    assert rows[0]['provider_rate'] == decimal.Decimal('3333.00')

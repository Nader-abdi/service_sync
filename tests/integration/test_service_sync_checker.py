import pytest
import decimal

from sqlalchemy import text

from components.models import ServiceSyncType
from components.service_sync_checker.services_data_sync_checker import main
from components.user_level_system import UserLevelService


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
def test_get_user_level_discount(panel_user_levels_discount_data, connection, users_spent, percent):
    user_level_service = UserLevelService(
        panel_id=1,
        panel_db='panel__test_panel',
        connection=connection,
    )
    assert user_level_service.get_assigned_level_for_user(users_spent).discount == percent


@pytest.mark.parametrize('panel_id, result', [[1, True], [2, False], [3, False]])
def test_is_levels_module_active(service_sync_checker_initial, panel_id, result, connection):
    user_level_service = UserLevelService(
        panel_id=panel_id,
        panel_db='panel__test_panel',
        connection=connection,
    )
    assert user_level_service.is_user_level_system_enabled() == result


def test_service_sync_checker_run_do_insert(provider_with_services, connection):
    """
    Service 1 – valid rate, no discount, no custom rate
    Service 2 – valid rate, custom rate with fixed price
    Service 3 – valid rate, custom rate with percentage
    Service 4 – invalid rate, no discount, no custom rate
    """

    main(insert_sync_tasks=True)

    rows = connection.execute(text("SELECT * FROM panel_service_update ORDER BY id;")).mappings().all()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['service_id'] == 1
    assert rows[0]['provider_id'] == '1'
    assert rows[0]['rate'] == decimal.Decimal('333.00')
    assert rows[0]['type'] == ServiceSyncType.SERVICE_SYNC_CHECKER

    rows = connection.execute(text("SELECT * FROM panel_service_sync_errors ORDER BY id;")).mappings().all()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['panel_id'] == 2
    assert rows[0]['service_id'] == 4
    assert rows[0]['provider_rate_counted'] == decimal.Decimal('333.00')
    assert rows[0]['provider_rate'] == decimal.Decimal('3333.00')


def test_service_sync_checker_run_no_insert(provider_with_services, connection):
    main(insert_sync_tasks=False)

    rows = connection.execute(text("SELECT * FROM panel_service_update ORDER BY id;")).mappings().all()

    assert len(rows) == 0

    rows = connection.execute(text("SELECT * FROM panel_service_sync_errors ORDER BY id;")).mappings().all()

    assert len(rows) == 1
    assert rows[0]['id'] == 1
    assert rows[0]['panel_id'] == 2
    assert rows[0]['service_id'] == 4
    assert rows[0]['provider_rate_counted'] == decimal.Decimal('333.00')
    assert rows[0]['provider_rate'] == decimal.Decimal('3333.00')

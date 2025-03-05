import pytest
import decimal
from components import user_levels_discount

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

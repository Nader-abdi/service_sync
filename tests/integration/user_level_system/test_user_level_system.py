import pytest
from decimal import Decimal

from sqlalchemy import text

from components.discount_service import UserDiscountService
from components.models import UserLevel
from components.service_price_calculator import ServicePriceCalculator
from components.service_sync_checker.services_data_sync_checker import get_panel_users_key
from components.user_service import get_user_by_apikey_encoded
from tests.helpers.data import create_user_levels


@pytest.fixture()
def panel_1_user_levels_discount_data(
        panel__panel_1,
        connection,
):
    create_user_levels(
        panel=panel__panel_1['panel'],
        levels=[
            UserLevel(id=1, total_spent=0, discount=0),
            UserLevel(id=2, total_spent=100, discount=10),
            UserLevel(id=3, total_spent=1000, discount=20),
            UserLevel(id=4, total_spent=10000, discount=30),
        ],
        connection=connection,
    )


@pytest.mark.parametrize(
    'user_spent, expected_provider_rate',
    [
        [0, Decimal('100.00')],
        [99, Decimal('100.00')],
        [100, Decimal('90.00')],
        [102, Decimal('90.00')],
        [1000, Decimal('80.00')],
        [10000, Decimal('70.00')],
        [100000, Decimal('70.00')],
    ],
)
def test_user_level_system(
        user_spent,
        expected_provider_rate,

        panel__panel_1,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        panel_1_user_levels_discount_data,
        connection,
):
    user = panel_1_as_provider_to_panel_2
    connection.execute(
        text(f"UPDATE {panel__panel_1['panel']['db']}.users SET spent = :spent WHERE id = :id"),
        {
            'spent': user_spent,
            'id': user['id'],
        },
    )
    connection.commit()

    provider_key = get_panel_users_key(
        connection,
        panel__panel_2['panel']['id'],
    )[panel__panel_1['provider']['provider_id']]
    user = get_user_by_apikey_encoded(
        provider_key,
        panel__panel_1['panel']['db'],
        connection,
    )
    discount_service = UserDiscountService(
        panel__panel_1['panel']['id'],
        panel__panel_1['panel']['db'],
        user,
        connection,
    )
    price = ServicePriceCalculator.calculate_price_rounded(
        Decimal('100.00'),
        discount_service.get_custom_rate(1),
        discount_service.get_user_discount(),
        discount_service.get_user_level_discount(),
    )
    assert price == expected_provider_rate

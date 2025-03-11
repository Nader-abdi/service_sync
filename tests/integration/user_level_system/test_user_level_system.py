import pytest
from decimal import Decimal

from sqlalchemy import text

from components.get_service_price_service import GetServicePriceService
from components.models import UserLevel, User, Service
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

    user = User(id=user['id'], spent=user_spent, discount=0)

    price_service = GetServicePriceService(
        user,
        panel__panel_1['panel']['id'],
        panel__panel_1['panel']['db'],
        connection,
    )
    price = price_service.get_user_service_price(Service(id=1, price=Decimal('100.00')))
    assert price == expected_provider_rate

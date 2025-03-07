import decimal

import pytest

from components.models import CustomRate, UserPriceMode, Service
from components.service_sync_checker.services_data_sync_checker import validate_dependent_price, RATE_FORMAT


@pytest.mark.parametrize(
    'panel_service, provider_service, custom_rate, discount, user_level_discount, expected_is_valid, expected_price',
    [
        # Case 1: No discounts, no custom rate, valid provider_rate
        (
            Service(id=1, provider_id=1, provider_rate=decimal.Decimal('10.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=1, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            None,
            None,
            None,
            True,
            decimal.Decimal('10.00')
        ),
        # Case 2: Custom rate with fixed price, valid provider_rate
        (
            Service(id=2, provider_id=1, provider_rate=decimal.Decimal('8.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=2, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            CustomRate(price=decimal.Decimal('8.00'), percent=UserPriceMode.VALUE),
            None,
            None,
            True,
            decimal.Decimal('8.00')
        ),
        # Case 3: Custom rate with percentage, valid provider_rate
        (
            Service(id=3, provider_id=1, provider_rate=decimal.Decimal('9.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=3, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            CustomRate(price=decimal.Decimal('90'), percent=UserPriceMode.PERCENT),
            None,
            None,
            True,
            decimal.Decimal('9.00')
        ),
        # Case 4: Discount, valid provider_rate
        (
            Service(id=4, provider_id=1, provider_rate=decimal.Decimal('9.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=4, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            None,
            decimal.Decimal('10.00'),
            None,
            True,
            decimal.Decimal('9.00')
        ),
        # Case 5: User level discount, valid provider_rate
        (
            Service(id=5, provider_id=1, provider_rate=decimal.Decimal('9.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=5, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            None,
            None,
            decimal.Decimal('10.00'),
            True,
            decimal.Decimal('9.00')
        ),
        # Case 6: Custom rate with fixed price, invalid provider_rate
        (
            Service(id=6, provider_id=1, provider_rate=decimal.Decimal('7.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=6, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            CustomRate(price=decimal.Decimal('8.00'), percent=UserPriceMode.VALUE),
            None,
            None,
            False,
            decimal.Decimal('8.00')
        ),
        # Case 7: Discount, valid provider_rate
        (
            Service(id=7, provider_id=1, provider_rate=decimal.Decimal('8.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=7, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            None,
            decimal.Decimal('20.00'),
            None,
            True,
            decimal.Decimal('8.00')
        ),
        # Case 8: User level discount, invalid provider_rate
        (
            Service(id=8, provider_id=1, provider_rate=decimal.Decimal('9.00'), price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            Service(id=8, provider_id=None, provider_rate=None, price=decimal.Decimal('10.00'), min=1, max=10, act=1),
            None,
            None,
            decimal.Decimal('20.00'),
            False,
            decimal.Decimal('8.00')
        ),
    ]
)
def test_validate_dependent_price(
        panel_service,
        provider_service,
        custom_rate,
        discount,
        user_level_discount,
        expected_is_valid,
        expected_price,
):
    is_valid, price = validate_dependent_price(
        panel_service,
        provider_service,
        custom_rate,
        discount,
        user_level_discount,
        RATE_FORMAT,
    )
    assert is_valid == expected_is_valid
    assert price == expected_price
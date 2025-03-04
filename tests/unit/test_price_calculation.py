from decimal import Decimal

import pytest

from components.models import CustomRate, UserPriceMode
from components.price_calculator import count_price


@pytest.mark.parametrize(
    "original_rate, custom_rate, user_discount, user_level_discount, expected",
    (
        (Decimal(10), None, None, None, Decimal(10)),
        (Decimal(10), None, Decimal(10), None, Decimal(9)),
        (Decimal(10), None, None, Decimal(10), Decimal(9)),
        (Decimal(10), None, Decimal(10), Decimal(10), Decimal(9)),
        (Decimal(10), CustomRate(price=Decimal('9.9'), percent=UserPriceMode.VALUE), None, None, Decimal('9.9')),
        (Decimal(10), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), None, None, Decimal('9.9')),
        (Decimal(10), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), Decimal(10), Decimal(10), Decimal('9.9')),
    ),
)
def test_count_price(original_rate, custom_rate, user_discount, user_level_discount, expected):
    assert count_price(
        original_rate,
        custom_rate,
        user_discount,
        user_level_discount,
    ) == expected

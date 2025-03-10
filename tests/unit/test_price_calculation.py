from decimal import Decimal

import pytest

from components.models import CustomRate, UserPriceMode
from components.price_calculator import count_provider_rate, count_provider_rate_rounded
from components.service_sync_checker.services_data_sync_checker import RATE_FORMAT


@pytest.mark.parametrize(
    "original_rate, custom_rate, user_discount, user_level_discount, expected",
    (
        (Decimal(10), None, None, None, Decimal(10)),
        (Decimal(10), None, Decimal(10), None, Decimal(9)),
        (Decimal(10), None, None, Decimal(10), Decimal(9)),
        # user discount overrides user level discount
        (Decimal(10), None, Decimal(10), Decimal(5), Decimal(9)),
        # custom rate tests for value and percent modes
        (Decimal(10), CustomRate(price=Decimal('9.9'), percent=UserPriceMode.VALUE), None, None, Decimal('9.9')),
        (Decimal(10), CustomRate(price=Decimal(95), percent=UserPriceMode.PERCENT), None, None, Decimal('9.5')),
        # custom rate overrides user discount and user level discount
        (Decimal(10), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), Decimal(10), Decimal(10), Decimal('9.9')),

        # pre-rounding
        (Decimal('0.0001'), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), None, None, Decimal('0.000099')),
        (Decimal('0.0010'), CustomRate(price=Decimal(94), percent=UserPriceMode.PERCENT), None, None, Decimal('0.00094')),
        (Decimal('0.0010'), CustomRate(price=Decimal(95), percent=UserPriceMode.PERCENT), None, None, Decimal('0.00095')),
        (Decimal('0.0010'), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), None, None, Decimal('0.00099')),
    ),
)
def test_count_price(original_rate, custom_rate, user_discount, user_level_discount, expected):
    assert count_provider_rate(
        original_rate,
        custom_rate,
        user_discount,
        user_level_discount,
    ) == expected


@pytest.mark.parametrize(
    "original_rate, custom_rate, user_discount, user_level_discount, expected",
    (
        (Decimal('0.0001'), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0001')),
        (Decimal('0.0010'), CustomRate(price=Decimal(94), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0009')),
        (Decimal('0.0010'), CustomRate(price=Decimal(95), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0010')),
        (Decimal('0.0010'), CustomRate(price=Decimal(99), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0010')),

        # testcases from https://github.com/perfectpanel/Panels
        # https://github.com/perfectpanel/Panels/blob/master/tests/unit/services/GetServicePriceServiceTest.php#L68
        (Decimal('0.0'), CustomRate(price=Decimal(1), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0')),
        (Decimal('0.00001'), CustomRate(price=Decimal(1), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0001')),

        # https://github.com/perfectpanel/Panels/blob/master/tests/unit/services/GetServicePriceServiceTest.php#L83
        (Decimal('0.0001'), CustomRate(price=Decimal(200), percent=UserPriceMode.PERCENT), None, None, Decimal('0.0002')),
        (Decimal('0.0001'), CustomRate(price=Decimal('0.5'), percent=UserPriceMode.VALUE), None, None, Decimal('0.5')),

        # https://github.com/perfectpanel/Panels/blob/master/tests/unit/services/GetServicePriceServiceTest.php#L100
        (Decimal('0.0001'), None, Decimal(10), None, Decimal('0.0001')),
        (Decimal('0.00001'), None, Decimal(10), None, Decimal('0.0001')),
    ),
)
def test_count_price_rounded(original_rate, custom_rate, user_discount, user_level_discount, expected):
    assert count_provider_rate_rounded(
        original_rate,
        custom_rate,
        user_discount,
        user_level_discount,
        RATE_FORMAT,
    ) == expected

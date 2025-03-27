import decimal

import pytest

from components.service_sync_checker.services_data_sync_checker import validate_dependent_price, PRICE_LIMIT


@pytest.mark.parametrize(
    'expected_provider_rate, provider_rate, expected_is_valid',
    [
        (decimal.Decimal('90.00'), decimal.Decimal('90.00'), True),
        (decimal.Decimal('90.00'), decimal.Decimal('90.01'), False),
        (decimal.Decimal('90.00'), decimal.Decimal('89.99'), False),
        (decimal.Decimal(0), decimal.Decimal(0), True),
        (decimal.Decimal(0), decimal.Decimal(0.01), True),
        (decimal.Decimal(PRICE_LIMIT + 1), 0, True)
    ]
)
def test_validate_dependent_price(expected_provider_rate, provider_rate, expected_is_valid):
    is_valid = validate_dependent_price(expected_provider_rate, provider_rate)
    assert is_valid == expected_is_valid

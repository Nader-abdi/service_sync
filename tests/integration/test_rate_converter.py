from unittest.mock import patch

import pytest
from decimal import Decimal

from cachetools import TTLCache, LRUCache

from components.services.converter import RateConverter
from tests.helpers.dump import load_dump


@pytest.fixture
def setup_exchange_rates(db_ddl):
    load_dump('tests/data/panels_exchange_rates.sql', 'test_panels')


@pytest.mark.parametrize(
    "incoming_currency, result_currency, amount, expected",
    [
        ('USD', 'RUB', Decimal('100'), Decimal('9143.73200')),
        ('RUB', 'USD', Decimal('9143.73200'), Decimal('100')),
        ('RUB', 'TRY', Decimal('9143.73200'), Decimal('3026.00000')),
        ('TRY', 'RUB', Decimal('3026.00000'), Decimal('9143.73200')),
        ('RUB', 'USD', Decimal('100'), Decimal('1.09365')),
        ('RUB', 'TRY', Decimal('100'), Decimal('33.09371')),
        ('TRY', 'RUB', Decimal('100'), Decimal('302.17224')),
    ]
)
def test_get_and_convert(
        setup_exchange_rates,
        connection,
        incoming_currency,
        result_currency,
        amount,
        expected
):
    converter = RateConverter(connection, LRUCache(maxsize=1))

    result = converter.get_and_convert(incoming_currency, result_currency, amount)

    assert result == expected, f'Expected {expected}, but got {result}'


def test_get_and_convert_cache(
        setup_exchange_rates,
        connection,
):
    expected = Decimal('9143.73200')

    cache = TTLCache(maxsize=1, ttl=60)
    converter = RateConverter(connection, cache)
    with (
        patch.object(
            converter,
            'get_all_latest_rates_from_db',
            wraps=converter.get_all_latest_rates_from_db,
        ) as mock_get_all_latest_rates_from_db
    ):
        result1 = converter.get_and_convert('USD', 'RUB', Decimal('100'))
        assert mock_get_all_latest_rates_from_db.call_count == 1

        result2 = converter.get_and_convert('USD', 'RUB', Decimal('100'))
        assert mock_get_all_latest_rates_from_db.call_count == 1  # second call hits the cache

        assert result1 == expected, f'Expected {expected}, but got {result1}'
        assert result2 == expected, f'Expected {expected}, but got {result2}'

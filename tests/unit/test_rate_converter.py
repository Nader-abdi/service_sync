from decimal import Decimal
from components.services.converter import RateConverter

def test_convert():
    rates = {
        'USD': Decimal('1'),
        'RUB': Decimal('91.43732')
    }
    amount = Decimal('100')
    incoming_currency = 'USD'
    result_currency = 'RUB'

    result = RateConverter.convert(incoming_currency, result_currency, amount, rates)
    expected = Decimal('9143.73200')

    assert result == expected, f'Expected {expected}, but got {result}'

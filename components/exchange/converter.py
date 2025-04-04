from decimal import ROUND_HALF_UP, Decimal
from typing import Mapping, Sequence

import cachetools
from sqlalchemy import Connection, text

from components.exchange.queries import (
    SELECT_ALL_RATES_QUERY,
    SELECT_LAST_CREATED_AT_FOR_BOTH_CURRENCIES,
    SELECT_MAX_CREATED_AT_EXCHANGE_RATES,
    SELECT_RATES_QUERY,
)

MIN_VALUE = Decimal('0.00001')
DECIMALS = 5


class RateConverter:
    cache: cachetools.Cache | None
    connection: Connection

    def __init__(
            self,
            connection: Connection,
            cache: cachetools.Cache | None = None,
    ):
        self.connection = connection
        self.cache = cache

    def get_and_convert(
            self,
            incoming_currency: str,
            result_currency: str,
            amount: Decimal,
    ) -> Decimal:
        if amount == 0:
            return Decimal('0')

        incoming_currency = incoming_currency.upper()
        result_currency = result_currency.upper()

        if incoming_currency == result_currency:
            return amount

        latest_rates = self.get_all_latest_rates()

        if incoming_currency in latest_rates and result_currency in latest_rates:
            rates = latest_rates
        else:
            rates = self.get_last_rates(incoming_currency, result_currency)

        return self.convert(
            incoming_currency,
            result_currency,
            amount,
            rates,
        )

    def get_last_rates(
            self,
            incoming_currency: str,
            result_currency: str,
    ) -> dict[str, Decimal]:
        last_row_date = self.connection.execute(
            text(SELECT_LAST_CREATED_AT_FOR_BOTH_CURRENCIES),
            {
                'incoming_currency': incoming_currency,
                'result_currency': result_currency,
            }
        ).scalar()

        result = self.connection.execute(
            text(SELECT_RATES_QUERY),
            {
                'incoming_currency': incoming_currency,
                'result_currency': result_currency,
                'created_at': last_row_date,
            },
        ).mappings().all()

        rates = self.db_rates_to_dict(result)
        return rates

    def get_all_latest_rates_from_db(self) -> dict[str, Decimal]:
        last_row_date_query = text(SELECT_MAX_CREATED_AT_EXCHANGE_RATES)
        last_row_date = self.connection.execute(last_row_date_query).scalar()

        rates_query = text(SELECT_ALL_RATES_QUERY)
        rates = self.connection.execute(
            rates_query,
            {'created_at': last_row_date},
        ).mappings().all()

        return self.db_rates_to_dict(rates)

    @cachetools.cachedmethod(
        lambda self: self.cache,
    )
    def get_all_latest_rates(self) -> dict[str, Decimal]:
        return self.get_all_latest_rates_from_db()

    @staticmethod
    def calculate(
            amount: Decimal,
            result_currency_rate: Decimal,
            incoming_currency_rate: Decimal,
    ) -> Decimal:
        if amount == 0:
            return Decimal('0')

        value = (amount * result_currency_rate / incoming_currency_rate).quantize(
            Decimal(10) ** -DECIMALS,
            rounding=ROUND_HALF_UP
        )

        return max(value, MIN_VALUE) * (1 if amount >= 0 else -1)

    @classmethod
    def convert(
            cls,
            incoming_currency: str,
            result_currency: str,
            amount: Decimal,
            rates: dict[str, Decimal],
    ) -> Decimal:
        if incoming_currency not in rates or result_currency not in rates:
            raise ValueError('Invalid exchange rates')

        incoming_currency_rate = rates[incoming_currency]
        result_currency_rate = rates[result_currency]

        return cls.calculate(
            amount,
            result_currency_rate,
            incoming_currency_rate,
        )

    @staticmethod
    def db_rates_to_dict(
            db_rates: Sequence[Mapping],
    ) -> dict[str, Decimal]:
        rates = {}
        for rate in db_rates:
            rates[rate['currency']] = Decimal(rate['rate'])

        return rates

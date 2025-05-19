import threading
from decimal import ROUND_HALF_UP, Decimal

import cachetools
from sqlalchemy import Connection

from components.models.panels import ExchangeRate
from components.repositories.exchange import ExchangeRateRepository

MIN_VALUE = Decimal('0.00001')
DECIMALS = 5

cache_lock = threading.Lock()


class RateConverter:
    cache: cachetools.Cache | None
    repository: ExchangeRateRepository

    def __init__(
            self,
            connection: Connection,
            cache: cachetools.Cache | None = None,
    ):
        self.repository = ExchangeRateRepository(connection)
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

        return self.convert(incoming_currency, result_currency, amount, rates)

    def get_last_rates(
            self,
            incoming_currency: str,
            result_currency: str,
    ) -> dict[str, Decimal]:
        last_row_date = self.repository.get_last_created_at_for_currencies(incoming_currency, result_currency)
        result = self.repository.get_rates_by_date(last_row_date, incoming_currency, result_currency)
        return self.db_rates_to_dict(result)

    def get_all_latest_rates_from_db(self) -> dict[str, Decimal]:
        last_row_date = self.repository.get_max_created_at()
        rates = self.repository.get_all_rates_by_date(last_row_date)
        return self.db_rates_to_dict(rates)

    @cachetools.cachedmethod(
        lambda self: self.cache,
        lock=lambda self: cache_lock,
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
            db_rates: list[ExchangeRate],
    ) -> dict[str, Decimal]:
        rates = {}
        for rate in db_rates:
            rates[rate.currency] = Decimal(rate.rate)

        return rates

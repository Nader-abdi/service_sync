from sqlalchemy import Connection, text

from components.models.panels import ExchangeRate


class ExchangeRateRepository:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def get_last_created_at_for_currencies(self, incoming_currency: str, result_currency: str) -> int:
        query = text("""
        SELECT created_at AS created_at
        FROM exchange_rates
        WHERE currency IN (:incoming_currency, :result_currency)
        GROUP BY created_at
        HAVING COUNT(id) = 2
        ORDER BY id DESC LIMIT 1;
        """)
        return self.connection.execute(query, {
            'incoming_currency': incoming_currency,
            'result_currency': result_currency,
        }).scalar_one()

    def get_rates_by_date(self, created_at: int, incoming_currency: str, result_currency: str) -> list[ExchangeRate]:
        query = text("""
        SELECT *
        FROM exchange_rates
        WHERE currency IN (:incoming_currency, :result_currency)
        AND created_at = :created_at;
        """)
        result = self.connection.execute(query, {
            'incoming_currency': incoming_currency,
            'result_currency': result_currency,
            'created_at': created_at,
        }).mappings()
        return [ExchangeRate.model_validate(result) for result in result]

    def get_max_created_at(self) -> int:
        query = text("SELECT MAX(created_at) FROM exchange_rates;")
        return self.connection.execute(query).scalar_one()

    def get_all_rates_by_date(self, created_at: int) -> list[ExchangeRate]:
        query = text("""
        SELECT *
        FROM exchange_rates
        WHERE created_at = :created_at;
        """)
        result = self.connection.execute(query, {'created_at': created_at}).mappings()
        return [ExchangeRate.model_validate(result) for result in result]

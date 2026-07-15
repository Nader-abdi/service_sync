import functools
import logging
from functools import lru_cache

from sqlalchemy import Connection, text

from components.models.panel import User
from components.models.panel.user_price import CustomRate
from components.repositories.user_level_system import UserLevelRepository


class UserNotFoundError(Exception):
    pass


class UserDiscountRepository:
    def __init__(
        self,
        panel_id: int,
        panel_db: str,
        user: User,
        connection: Connection,
    ) -> None:
        self.panel_id = panel_id
        self.panel_db = panel_db
        self.user = user
        self.connection = connection
        self.user_level_service = UserLevelRepository(self.panel_id, self.panel_db, self.connection)

    @functools.lru_cache(maxsize=1)
    def get_custom_rates(self, service_id: int) -> dict[int, CustomRate]:
        custom_rates = {}
        query = f"""
            SELECT
            user_prices.sid as service_id,
            user_prices.price as price,
            user_prices.percent as percent FROM `{self.panel_db}`.`user_prices`
            WHERE user_prices.uid = :user_id and user_prices.price IS NOT NULL and user_prices.sid = :service_id;
            """

        try:
            raw_results = self.connection.execute(
                text(query),
                {'user_id': self.user.id, 'service_id': service_id},
            ).mappings().all()
            custom_rates = {
                raw_result['service_id']: CustomRate(price=raw_result['price'], percent=raw_result['percent'])
                for raw_result in raw_results
            }
        except Exception as e:
            logging.exception(f"Provider: {self.panel_db}: failed to get custom rates: {e}")

        return custom_rates

    def get_custom_rate(self, service_id: int) -> CustomRate | None:
        custom_rates = self.get_custom_rates(service_id)
        return custom_rates.get(service_id)

    @lru_cache(maxsize=1)
    def get_custom_rates_for_user(self) -> dict[int, CustomRate]:
        custom_rates = {}
        query = f"""
            SELECT
            user_prices.sid as service_id,
            user_prices.price as price,
            user_prices.percent as percent FROM `{self.panel_db}`.`user_prices`
            WHERE user_prices.uid = :user_id and user_prices.price IS NOT NULL;
            """

        try:
            raw_results = self.connection.execute(
                text(query),
                {'user_id': self.user.id},
            ).mappings().all()

            custom_rates = {
                raw_result['service_id']: CustomRate(price=raw_result['price'], percent=raw_result['percent'])
                for raw_result in raw_results
            }
        except Exception as e:
            logging.exception(f"Provider: {self.panel_db}: failed to get custom rates: {e}")
        return custom_rates

    def get_custom_rate_for_user(self, service_id: int) -> CustomRate | None:
        return self.get_custom_rates_for_user().get(service_id)

    @lru_cache(maxsize=1)
    def get_user_level_discount(self) -> int:
        if self.user_level_service.is_user_level_system_enabled():
            user_level_discount = self.user_level_service.get_assigned_level_for_user(self.user.spent).discount
        else:
            user_level_discount = 0
        return user_level_discount

    def get_user_discount(self) -> int:
        return self.user.discount

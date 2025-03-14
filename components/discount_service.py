import logging

from pp_python_libs.crypto import get_decrypted_key
from sqlalchemy import Connection, text

from components.models import CustomRate, User
from components.user_level_system import UserLevelService
from config import CRYPTO_CONFIG


class UserNotFoundError(Exception):
    pass


class UserDiscountService:
    def __init__(
            self,
            panel_id: int,
            panel_db: str,
            connection: Connection,
            user_apikey_encoded: str,
    ) -> None:
        self.panel_id = panel_id
        self.panel_db = panel_db
        self.connection = connection
        self.user_level_service = UserLevelService(self.panel_id, self.panel_db, self.connection)
        self.custom_rates: dict[int, CustomRate] | None = None
        self.user_level_discount: int | None = None

        user = self.get_user_by_apikey_encoded(user_apikey_encoded)
        if not user:
            raise UserNotFoundError("User not found, cannot calculate discount.")
        self.user = user

    def get_custom_rates(self) -> dict[int, CustomRate]:
        if self.custom_rates is not None:
            return self.custom_rates

        result = {}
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
            result = {
                raw_result['service_id']: CustomRate(price=raw_result['price'], percent=raw_result['percent'])
                for raw_result in raw_results
            }
        except Exception as e:
            logging.exception(f"Provider: {self.panel_db}: failed to get custom rates: {e}")

        self.custom_rates = result
        return self.custom_rates

    def get_custom_rate(self, service_id: int) -> CustomRate | None:
        if not self.custom_rates:
            self.custom_rates = self.get_custom_rates()
        return self.custom_rates.get(service_id)

    def get_user_level_discount(self) -> int:
        if self.user_level_discount is not None:
            return self.user_level_discount

        if self.user_level_service.is_user_level_system_enabled():
            self.user_level_discount = self.user_level_service.get_assigned_level_for_user(self.user.spent).discount
        else:
            self.user_level_discount = 0
        return self.user_level_discount

    def get_user_discount(self) -> int:
        return self.user.discount

    def get_user_by_apikey_encoded(self, apikey_encoded: str) -> User | None:
        apikey = get_decrypted_key(
            apikey_encoded.encode(),
            CRYPTO_CONFIG,
        )
        query = f"""
        SELECT id, spent, discount FROM `{self.panel_db}`.`users`
        WHERE `users`.apikey_hash = :apikey and `users`.apikey_hash is not null and `users`.apikey_hash <> ""
        """
        result = self.connection.execute(text(query), {'apikey': apikey}).mappings().one_or_none()
        return User(
            id=result['id'],
            spent=result['spent'],
            discount=result['discount'],
        ) if result else None

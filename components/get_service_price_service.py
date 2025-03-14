import logging
from decimal import Decimal

from sqlalchemy import Connection, text

from components.models import CustomRate, Service, User
from components.service_price_calculator import ServicePriceCalculator
from components.user_level_system import UserLevelService


class GetServicePriceService:
    panel_id: int
    panel_db: str
    user: User
    user_level_service: UserLevelService
    user_level_discount: int | None = None
    custom_rates: dict[int, CustomRate] | None = None

    def __init__(
            self,
            user: User,
            panel_id: int,
            panel_db: str,
            connection: Connection,
    ) -> None:
        self.user = user
        self.panel_id = panel_id
        self.panel_db = panel_db
        self.connection = connection
        self.user_level_service = UserLevelService(self.panel_id, self.panel_db, self.connection)

    def get_user_service_price(
            self,
            service: Service,
    ) -> Decimal:
        custom_rates = self.get_custom_rates()
        user_level_discount = self.get_user_level_discount()
        return ServicePriceCalculator.calculate_price_rounded(
            service.price,
            custom_rates.get(service.id),
            self.user.discount,
            user_level_discount,
        )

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
                {
                    'user_id': self.user.id,
                },
            ).mappings().all()
            result = {
                raw_result['service_id']: CustomRate(price=raw_result['price'], percent=raw_result['percent'])
                for raw_result in raw_results
            }
        except Exception as e:
            logging.exception(f"Provider: {self.panel_db}: failed to get custom rates: {e}")

        self.custom_rates = result
        return self.custom_rates

    def get_user_level_discount(self) -> int:
        if self.user_level_discount is not None:
            return self.user_level_discount

        if self.user_level_service.is_user_level_system_enabled():
            self.user_level_discount = self.user_level_service.get_assigned_level_for_user(self.user.spent).discount
        else:
            self.user_level_discount = 0
        return self.user_level_discount

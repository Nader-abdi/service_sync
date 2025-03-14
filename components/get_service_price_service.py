import logging
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import Connection, text

from components.models import MIN_PRICE, RATE_FORMAT, CustomRate, Service, User, UserPriceMode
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
    ):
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

        return self.calculate_price(
            service.price,
            custom_rates.get(service.id),
            self.user.discount,
            user_level_discount,
        )

    @classmethod
    def calculate_price(
            cls,
            original_price: Decimal,
            custom_rate: CustomRate | None,
            user_discount: int,
            user_level_discount: int | None = None,
    ) -> Decimal:
        """
        Calculate the price for the user based on the original rate and discounts.
        Discount priority: custom_rate -> discount -> user_level_discount.

        :param original_price: The original rate for the service.
        :param custom_rate: The custom rate for the user for a specific service.
        :param user_discount: The discount for the user for all services.
        :param user_level_discount: The discount for the user based on the amount of money spent.
        :return: The resulting price.
        """
        price = original_price
        if custom_rate is not None:
            price = cls.get_custom_rate_price(price, custom_rate)
        elif user_discount:
            price = cls.get_price_by_discount(price, user_discount)
        elif user_level_discount:
            price = cls.get_price_by_discount(price, user_level_discount)
        return price

    @classmethod
    def get_price_formatted(
            cls,
            original_price: Decimal,
            custom_rate: CustomRate | None,
            user_discount: int,
            user_level_discount: int | None = None,
    ) -> Decimal:
        price = cls.calculate_price(original_price, custom_rate, user_discount, user_level_discount)
        price = cls.validate_min_price(price)
        return cls.round_price(price)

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
        except Exception:
            logging.exception(f"Provider: {self.panel_db}: failed to get custom rates")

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

    @staticmethod
    def validate_min_price(price: Decimal) -> Decimal:
        """
        Prevent the price from being lower than the minimum price so rounding won't cause it to be zero.
        Zero price can only be achieved from a zero original price, thus it is allowed.
        """
        if price != 0 and price < MIN_PRICE:
            price = MIN_PRICE
        return price

    @staticmethod
    def round_price(price: Decimal) -> Decimal:
        rounding_precision = Decimal(10) ** -RATE_FORMAT
        return price.quantize(rounding_precision, rounding=ROUND_HALF_UP)

    @staticmethod
    def get_custom_rate_price(price: Decimal, custom_rate: CustomRate) -> Decimal:
        if custom_rate.percent == UserPriceMode.PERCENT:
            price = (price / 100) * custom_rate.price
        else:
            price = custom_rate.price
        return price

    @staticmethod
    def get_price_by_discount(original_price: Decimal, discount: int) -> Decimal:
        """
        Calculate the price for the user based on the original rate and discount.

        :param original_price: The original rate for the service.
        :param discount: The discount for the user.
        :return: The resulting price.
        """
        return original_price - original_price * (Decimal(discount) / 100)

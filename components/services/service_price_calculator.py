from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from components.models.panel.user_price import CustomRate, UserPriceMode
from config import MIN_PRICE, RATE_FORMAT


class ServicePriceCalculator:
    """
    The class is responsible for calculating the price for the user based on the original rate and discounts.
    """

    @classmethod
    def calculate_auto_price(
            cls,
            provider_rate: Decimal,
            auto_rate_fixed: Decimal,
            auto_rate_percent: int,
            auto_rate_format: int,
    ) -> Decimal:
        """
        Calculate price for resold service based on provider rate and extra charges.
        """
        if not isinstance(provider_rate, Decimal):
            raise ValueError('Invalid price data')

        price = ((provider_rate / 100) * auto_rate_percent) + provider_rate + auto_rate_fixed
        return cls.round_service_price(price, precision=auto_rate_format)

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
    def calculate_price_rounded(
            cls,
            original_price: Decimal,
            custom_rate: CustomRate | None,
            user_discount: int,
            user_level_discount: int | None = None,
    ) -> Decimal:
        price = cls.calculate_price(original_price, custom_rate, user_discount, user_level_discount)
        price = cls.validate_min_price(price)
        return cls.round_price(price)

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
    def round_price(price: Decimal, precision: int = RATE_FORMAT) -> Decimal:
        """
        General rounding function for the prices.
        """
        rounding_precision = Decimal(10) ** -precision
        return price.quantize(rounding_precision, rounding=ROUND_HALF_UP)

    @staticmethod
    def round_service_price(price: Decimal, precision: int) -> Decimal:
        """
        Reseller's price rounding function.
        This function is used to round the price for the reseller. Always round up to avoid negative profits.

        >>> ServicePriceCalculator.round_service_price(Decimal(0.0019999999999), 3) == Decimal('0.002')
        >>> ServicePriceCalculator.round_service_price(Decimal(0.0019999999999), 2) == Decimal('0.01')
        >>> ServicePriceCalculator.round_service_price(Decimal(0.0019999999999), 1) == Decimal('0.1')
        >>> ServicePriceCalculator.round_service_price(Decimal(0.0019999999999), 0) == Decimal('1')
        """
        rounding_precision = Decimal(10) ** -precision
        return price.quantize(rounding_precision, ROUND_CEILING)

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
        """
        return original_price - original_price * (Decimal(discount) / 100)

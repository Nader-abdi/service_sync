import decimal

from components.models import CustomRate, UserPriceMode

MIN_PRICE = decimal.Decimal('0.0001')  # TODO check value. It is set in config and always is static.


def count_provider_rate(
        original_rate: decimal.Decimal,
        custom_rate: CustomRate | None,
        user_discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
) -> decimal.Decimal:
    """
    Calculate the price for the user based on the original rate and discounts.
    Discount priority: custom_rate -> discount -> user_level_discount.

    :param original_rate: The original rate for the service.
    :param custom_rate: The custom rate for the user for a specific service.
    :param user_discount: The discount for the user for all services.
    :param user_level_discount: The discount for the user based on the amount of money spent.
    :return: The resulting price.
    """
    price = original_rate
    if custom_rate is not None:
        if custom_rate.percent == UserPriceMode.PERCENT:
            price = (price / 100) * custom_rate.price
        else:
            price = custom_rate.price
    elif user_discount:
        price = price - price * (user_discount / 100)
    elif user_level_discount:
        price = price - price * (user_level_discount / 100)

    return price


def format_price(price: decimal.Decimal) -> decimal.Decimal:
    """
    Format the price based on the minimum price.

    :param price: The price to format.
    :return: The formatted price.
    """
    min_price = MIN_PRICE
    if price != 0 and price < min_price:
        return min_price
    return price

def count_provider_rate_rounded(
        original_rate: decimal.Decimal,
        custom_rate: CustomRate | None,
        user_discount: decimal.Decimal | None,
        user_level_discount: decimal.Decimal | None,
        service_auto_rate_format: int,
) -> decimal.Decimal:
    """
    Calculate the price for the user based on the original rate and discounts and apply rounding.
    Discount priority: custom_rate -> discount -> user_level_discount.

    :param original_rate: The original rate for the service.
    :param custom_rate: The custom rate for the user for a specific service.
    :param user_discount: The discount for the user for all services.
    :param user_level_discount: The discount for the user based on the amount of money spent.
    :param service_auto_rate_format: The number of digits after the decimal point.
    :return: The resulting price.
    """
    price = count_provider_rate(original_rate, custom_rate, user_discount, user_level_discount)
    price = format_price(price)
    rounding_precision = decimal.Decimal(10) ** -service_auto_rate_format
    price = price.quantize(rounding_precision, decimal.ROUND_HALF_UP)
    return price

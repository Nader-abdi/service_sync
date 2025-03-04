import decimal

from components.models import CustomRate, UserPriceMode


def count_price(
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

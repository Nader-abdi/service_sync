import decimal

from components.discount_service import UserDiscountService
from components.models import CustomRate
from components.enums import UserPriceMode
from components.service_sync_checker.services_data_sync_checker import get_panel_users_key
from components.user_service import get_user_by_apikey_encoded
from tests.helpers.data import set_panel_user_custom_rates


def test_get_panel_custom_rates(
        panel__panel_1,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
):
    user = panel_1_as_provider_to_panel_2
    set_panel_user_custom_rates(
        panel__panel_1['panel'],
        user['id'],
        1,
        CustomRate(price=decimal.Decimal(10), percent=UserPriceMode.VALUE),
        connection,
    )

    provider_key = get_panel_users_key(
        connection,
        panel__panel_2['panel']['id'],
    )[panel__panel_1['provider']['provider_id']]
    user = get_user_by_apikey_encoded(
        provider_key,
        panel__panel_1['panel']['db'],
        connection,
    )
    price_service = UserDiscountService(
        panel__panel_1['panel']['id'],
        panel__panel_1['panel']['db'],
        user,
        connection,
    )
    custom_rates = price_service.get_custom_rates()

    assert custom_rates[1].price == decimal.Decimal(10)
    assert custom_rates[1].percent == UserPriceMode.VALUE

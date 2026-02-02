import decimal

from components.repositories.discounts import UserDiscountRepository
from components.models.panel.user_price import CustomRate, UserPriceMode
from components.service_sync_checker.services_data_sync_checker import get_panel_users_key
from components.repositories.users import UsersRepository
from tests.helpers.data import set_panel_user_custom_rates


def test_get_panel_custom_rates(
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
):
    user = panel_1_as_provider_to_panel_2
    set_panel_user_custom_rates(
        panel__panel_1,
        user['id'],
        1,
        CustomRate(price=decimal.Decimal(10), percent=UserPriceMode.VALUE),
        connection,
    )

    provider_key = get_panel_users_key(
        connection,
        panel__panel_2.id,
    )[panel__panel_1_provider.provider_id]
    user = UsersRepository(connection).get_user_by_apikey_encoded(
        provider_key,
        panel__panel_1.db,
    )
    price_service = UserDiscountRepository(
        panel__panel_1.id,
        panel__panel_1.db,
        user,
        connection,
    )
    custom_rates = price_service.get_custom_rates(1)

    assert custom_rates[1].price == decimal.Decimal(10)
    assert custom_rates[1].percent == UserPriceMode.VALUE

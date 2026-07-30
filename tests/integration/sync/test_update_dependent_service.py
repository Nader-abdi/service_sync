from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from cachetools import LRUCache
from sqlalchemy import text

from components.repositories.panels import PanelsRepository
from components.repositories.service_updates import ServiceUpdatesRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.services.converter import RateConverter
from components.models.panel import Service, Category
from components.models.panels import AdditionalServices, Panel
from components.services.service_sync import ServiceSync
from components.service_sync_checker.services_data_sync_checker import get_panel_users_key
from components.repositories.users import UsersRepository


@pytest.mark.parametrize(
    'provider_service_fixture, provider_category_fixture, user_panel_fixture, panel_service_fixture, expected_price, expected_act, expected_cancel, expected_to_be_updated',
    [
        ('service_panel_1_hidden_for_users', 'category_panel_1', 'panel__panel_2', 'service_panel_2_resells_hidden_service_auto_status', Decimal('101'), 0, 0, True),
        ('service_panel_1_hidden_for_users', 'category_panel_1', 'panel__panel_2', 'service_panel_2_resells_hidden_service_no_auto_status', Decimal('101'), 1, 0, True),
        ('service_panel_1_hidden_for_users', 'category_panel_1', 'panel__panel_3', 'service_panel_3_resells_hidden_service_auto_status', Decimal('101'), 1, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_fixed_rate', Decimal('101'), 1, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_fixed_and_percent_rate', Decimal('111'), 1, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_fixed_rate_to_be_rounded', Decimal('100.01'), 1, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_no_changes', Decimal('110'), 1, 0, False),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_auto_disabled', Decimal('100500'), 1, 0, False),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_auto_status_disabled', Decimal('101'), 0, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_auto_cancel_disabled', Decimal('100'), 1, 0, True),
        ('service_panel_1_basic', 'category_panel_1', 'panel__panel_2', 'service_panel_2_auto_cancel_enabled', Decimal('100'), 1, 0, True),
        ('service_panel_1_cancel_enabled', 'category_panel_1', 'panel__panel_2', 'service_panel_2_auto_cancel_enables_cancel', Decimal('100'), 1, 1, True),
    ],
)
def test_update_dependent_service(
        provider_category_fixture: Category,
        provider_service_fixture: Service,
        user_panel_fixture: Panel,
        panel_service_fixture: Service,
        expected_price: Decimal,
        expected_act: bool,
        expected_cancel: int,
        expected_to_be_updated: bool,
        request,

        panel__panel_1,  # provider panel
        panel__panel_1_provider: AdditionalServices,  # provider associated with panel 1
        converter: RateConverter,
        connection,
):
    provider_service = request.getfixturevalue(provider_service_fixture)
    provider_category = request.getfixturevalue(provider_category_fixture)
    user_panel = request.getfixturevalue(user_panel_fixture)
    panel_service = request.getfixturevalue(panel_service_fixture)

    provider_key = get_panel_users_key(
        connection,
        user_panel.id,
    )[panel__panel_1_provider.provider_id]
    user = UsersRepository(connection).get_user_by_apikey_encoded(
        provider_key,
        panel__panel_1.db,
    )
    sync_service = ServiceSync(
        MagicMock(),
        PanelsRepository(connection, LRUCache(maxsize=100)),
        ServicesRepository(connection),
        UsersRepository(connection),
        SyncLogRepository(connection),
        ServiceUpdatesRepository(connection),
        converter,
        MagicMock(),
    )
    sync_service.update_dependent_service(
        user=user,
        panel=user_panel,
        panel_service=panel_service,
        provider_panel=panel__panel_1,
        provider=panel__panel_1_provider,
        provider_service=provider_service,
        provider_category=provider_category,
    )

    # assert
    updated_service = connection.execute(
        text(f"SELECT * FROM {user_panel.db}.services WHERE id = :id"),
        {'id': panel_service.id}
    ).mappings().one()

    assert updated_service['provider_id'] == panel__panel_1_provider.provider_id
    assert updated_service['provider_service_id'] == str(provider_service.id)

    assert updated_service['provider_min'] == provider_service.min
    assert updated_service['provider_max'] == provider_service.max
    assert updated_service['provider_increment'] == provider_service.increment

    assert updated_service['provider_rate'] == provider_service.price
    assert updated_service['provider_rate_converted'] is None  # panel_1 and panel_2 have same currency
    assert updated_service['price'] == expected_price
    assert updated_service['act'] == expected_act
    assert updated_service['cancel'] == expected_cancel


@pytest.mark.parametrize(
    'provider_service_fixture, panel_service_fixture, expected_refill_type, expected_refill_days, expected_to_be_updated',
    [
        ('service_panel_1_with_refill', 'service_panel_2_auto_refill_disabled', 0, None, False),
        ('service_panel_1_with_refill', 'service_panel_2_auto_refill_enabled', 1, 30, True),
        ('service_panel_1_without_refill', 'service_panel_2_provider_refill_disabled', 1, None, True),
    ],
)
def test_update_dependent_service_refill(
        provider_service_fixture: str,
        panel_service_fixture: str,
        expected_refill_type: int,
        expected_refill_days: int | None,
        expected_to_be_updated: bool,
        request,

        panel__panel_1,
        panel__panel_1_provider,
        converter,
        connection,
):
    provider_service = request.getfixturevalue(provider_service_fixture)
    panel_service = request.getfixturevalue(panel_service_fixture)
    user_panel = request.getfixturevalue('panel__panel_2')
    provider_category = request.getfixturevalue('category_panel_1')

    provider_key = get_panel_users_key(
        connection,
        user_panel.id,
    )[panel__panel_1_provider.provider_id]
    user = UsersRepository(connection).get_user_by_apikey_encoded(
        provider_key,
        panel__panel_1.db,
    )
    sync_service = ServiceSync(
        MagicMock(),
        PanelsRepository(connection, LRUCache(maxsize=100)),
        ServicesRepository(connection),
        UsersRepository(connection),
        SyncLogRepository(connection),
        ServiceUpdatesRepository(connection),
        converter,
        MagicMock(),
    )
    is_updated = sync_service.update_dependent_service(
        user=user,
        panel=user_panel,
        panel_service=panel_service,
        provider_panel=panel__panel_1,
        provider=panel__panel_1_provider,
        provider_service=provider_service,
        provider_category=provider_category,
    )

    assert is_updated == expected_to_be_updated

    updated_service = connection.execute(
        text(f"SELECT * FROM {user_panel.db}.services WHERE id = :id"),
        {'id': panel_service.id}
    ).mappings().one()

    assert updated_service['refill_type'] == expected_refill_type
    assert updated_service['refill_days'] == expected_refill_days

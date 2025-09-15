from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from cachetools import LRUCache
from sqlalchemy import text

from components.repositories.panels import PanelsRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.services.converter import RateConverter
from components.models.panel import Service, Category
from components.models.panel.sync_log import SyncLogReason
from components.models.panels import AdditionalServices
from components.services.service_sync import ServiceSync
from components.service_sync_checker.services_data_sync_checker import get_panel_users_key
from components.repositories.users import UsersRepository


@pytest.mark.parametrize(
    'provider_service_fixture, provider_category_fixture, panel_service_fixture, expected_price, expected_to_be_updated',
    [
        ('service_panel_1_basic', 'category_panel_1', 'service_panel_2_fixed_rate', Decimal('101'), True),
        ('service_panel_1_basic', 'category_panel_1', 'service_panel_2_fixed_and_percent_rate', Decimal('111'), True),
        ('service_panel_1_basic', 'category_panel_1', 'service_panel_2_fixed_rate_to_be_rounded', Decimal('100.01'), True),
        ('service_panel_1_basic', 'category_panel_1', 'service_panel_2_no_changes', Decimal('110'), False),
        ('service_panel_1_basic', 'category_panel_1', 'service_panel_2_auto_disabled', Decimal('100500'), False),
    ],
)
def test_update_dependent_service(
        provider_category_fixture: Category,
        provider_service_fixture: Service,
        panel_service_fixture: Service,
        expected_price: Decimal,
        expected_to_be_updated: bool,
        request,

        panel__panel_1,  # provider panel
        panel__panel_2,  # user panel
        panel__panel_1_provider: AdditionalServices,  # provider associated with panel 1
        converter: RateConverter,
        connection,
):
    provider_service = request.getfixturevalue(provider_service_fixture)
    provider_category = request.getfixturevalue(provider_category_fixture)
    panel_service = request.getfixturevalue(panel_service_fixture)

    provider_key = get_panel_users_key(
        connection,
        panel__panel_2.id,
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
        converter,
    )
    sync_service.update_dependent_service(
        user=user,
        panel=panel__panel_2,
        panel_service=panel_service,
        provider_panel=panel__panel_1,
        provider=panel__panel_1_provider,
        provider_service=provider_service,
        provider_category=provider_category,
    )

    # assert
    updated_service = connection.execute(
        text(f"SELECT * FROM {panel__panel_2.db}.services WHERE id = :id"),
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

    log = connection.execute(
        text(f"SELECT * FROM {panel__panel_2.db}.sync_log WHERE service_id = :id"),
        {'id': panel_service.id}
    ).mappings().one_or_none()
    if not expected_to_be_updated:
        assert log is None
    else:
        assert log['provider_min'] == provider_service.min
        assert log['provider_max'] == provider_service.max
        assert log['provider_increment'] == provider_service.increment
        assert log['provider_rate'] == provider_service.price
        assert log['provider_rate_converted'] is None
        assert log['provider_status'] == provider_service.act
        assert log['provider_currency'] == panel__panel_1_provider.currency
        assert log['old_min'] == panel_service.min
        assert log['old_max'] == panel_service.max
        assert log['old_increment'] == provider_service.increment
        assert log['old_rate'] == panel_service.price
        assert log['old_status'] == panel_service.act
        assert log['old_cancel'] == panel_service.cancel
        assert log['old_refill_days'] == panel_service.refill_days
        assert log['reason'] == SyncLogReason.CRON_SYNC_SERVICES

from decimal import Decimal

import pytest
from cachetools import LRUCache

from components.services.converter import RateConverter
from components.models.panels import PanelServicesRelation
from tests.helpers.data import create_service, create_category, save_relation


@pytest.fixture
def category_panel_1(
        panel__panel_1,
        connection,
):
    return create_category(
        panel__panel_1.db,
        connection,
    )


@pytest.fixture
def category_panel_2(
        panel__panel_2,
        connection,
):
    return create_category(
        panel__panel_2.db,
        connection,
    )


@pytest.fixture
def service_panel_1_basic(
        panel__panel_1,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('100.00'),
            'provider_id': None,
            'provider_service_id': None,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=None,
        parent_provider_id=None,
        parent_service_id=None,
        parent_provider_type=None,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service

@pytest.fixture
def service_panel_1_hidden_for_users(
        panel__panel_1,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 2,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('100.00'),
            'provider_id': None,
            'provider_service_id': None,
            'hidden_for_users': 1,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=None,
        parent_provider_id=None,
        parent_service_id=None,
        parent_provider_type=None,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_1_cancel_enabled(
        panel__panel_1,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 3,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('100.00'),
            'provider_id': None,
            'provider_service_id': None,
            'cancel': 1,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=None,
        parent_provider_id=None,
        parent_service_id=None,
        parent_provider_type=None,
    )
    save_relation(relation, connection_postgresql)
    return service


@pytest.fixture
def service_panel_2_fixed_rate(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('1'),
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_fixed_rate_to_be_rounded(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('0.0001'),  # service auto rate format is 2, expect round up to 100.01 after sync
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_fixed_and_percent_rate(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('1'),
            'auto_rate_percent': 10,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_no_changes(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 2,
            'price': Decimal('110.00'),
            'provider_rate': service_panel_1_basic.price,
            'provider_id': 1,
            'provider_service_id': '1',
            'auto_rate': 1,
            'auto_rate_percent': 10,
            'provider_min': service_panel_1_basic.min,
            'provider_max': service_panel_1_basic.max,
            'provider_increment': service_panel_1_basic.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_disabled(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 3,
            'price': Decimal('100500.00'),
            'provider_rate': service_panel_1_basic.price,
            'provider_id': 1,
            'provider_service_id': '1',
            'min': 5,
            'max': 5,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_basic.min,
            'provider_max': service_panel_1_basic.max,
            'provider_increment': service_panel_1_basic.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_status_disabled(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 4,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_basic.price,
            'provider_id': 1,
            'provider_service_id': '1',
            'min': 5,
            'max': 5,
            'act': 0,
            'auto_rate': 1,
            'auto_rate_fixed': Decimal(1),
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'auto_status': 0,
            'provider_min': service_panel_1_basic.min,
            'provider_max': service_panel_1_basic.max,
            'provider_increment': service_panel_1_basic.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_cancel_disabled(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 6,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_basic.price,
            'provider_id': 1,
            'provider_service_id': '1',
            'cancel': 1,
            'auto_cancel': 0,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_basic.min,
            'provider_max': service_panel_1_basic.max,
            'provider_increment': service_panel_1_basic.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_cancel_enabled(
        service_panel_1_basic,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 7,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_basic.price,
            'provider_id': 1,
            'provider_service_id': '1',
            'cancel': 1,
            'auto_cancel': 1,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_basic.min,
            'provider_max': service_panel_1_basic.max,
            'provider_increment': service_panel_1_basic.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_basic.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_cancel_enables_cancel(
        service_panel_1_cancel_enabled,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 8,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_cancel_enabled.price,
            'provider_id': 1,
            'provider_service_id': '3',
            'cancel': 0,
            'auto_cancel': 1,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_cancel_enabled.min,
            'provider_max': service_panel_1_cancel_enabled.max,
            'provider_increment': service_panel_1_cancel_enabled.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_cancel_enabled.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_resells_hidden_service_auto_status(
        service_panel_2_fixed_rate,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 5,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': 1,
            'provider_service_id': '2',
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('1'),
            'auto_status': 1,
            'act': 1,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_2_fixed_rate.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_resells_hidden_service_no_auto_status(
        service_panel_1_hidden_for_users,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 5,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': 1,
            'provider_service_id': '2',
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('1'),
            'auto_status': 0,
            'act': 1,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_hidden_for_users.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_3_resells_hidden_service_auto_status(
        service_panel_1_hidden_for_users,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_3,
        panel_1_as_provider_to_panel_3,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_3.db,
        connection=connection,
        attributes={
            'id': 1,
            'price': Decimal('90.00'),
            'provider_rate': Decimal('90.00'),  # not updated yet
            'provider_id': panel__panel_1_provider.provider_id,
            'provider_service_id': str(service_panel_1_hidden_for_users.id),
            'auto_rate': 1,
            'auto_rate_fixed': Decimal('1'),
            'auto_status': 1,
            'act': 0,  # not updated yet
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_3.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_hidden_for_users.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_1_with_refill(
        panel__panel_1,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 4,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('100.00'),
            'provider_id': None,
            'provider_service_id': None,
            'refill_type': 1,  # BY_PROVIDER
            'refill_days': 30,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=None,
        parent_provider_id=None,
        parent_service_id=None,
        parent_provider_type=None,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_1_without_refill(
        panel__panel_1,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_1.db,
        connection=connection,
        attributes={
            'id': 5,
            'price': Decimal('100.00'),
            'provider_rate': Decimal('100.00'),
            'provider_id': None,
            'provider_service_id': None,
            'refill_type': 0,  # OFF
            'refill_days': None,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=None,
        parent_provider_id=None,
        parent_service_id=None,
        parent_provider_type=None,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_refill_disabled(
        service_panel_1_with_refill,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 9,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_with_refill.price,
            'provider_id': 1,
            'provider_service_id': str(service_panel_1_with_refill.id),
            'refill_type': 0,  # OFF — should not be updated
            'refill_days': None,
            'auto_refill': 0,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_with_refill.min,
            'provider_max': service_panel_1_with_refill.max,
            'provider_increment': service_panel_1_with_refill.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_with_refill.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_auto_refill_enabled(
        service_panel_1_with_refill,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 10,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_with_refill.price,
            'provider_id': 1,
            'provider_service_id': str(service_panel_1_with_refill.id),
            'refill_type': 0,  # OFF — should be updated to BY_PROVIDER with refill_days=30
            'refill_days': None,
            'auto_refill': 1,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_with_refill.min,
            'provider_max': service_panel_1_with_refill.max,
            'provider_increment': service_panel_1_with_refill.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_with_refill.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_2_provider_refill_disabled(
        service_panel_1_without_refill,
        panel__panel_1,
        panel__panel_1_provider,
        panel__panel_2,
        panel_1_as_provider_to_panel_2,
        connection,
        connection_postgresql,
):
    service = create_service(
        panel_db=panel__panel_2.db,
        connection=connection,
        attributes={
            'id': 11,
            'price': Decimal('100.00'),
            'provider_rate': service_panel_1_without_refill.price,
            'provider_id': 1,
            'provider_service_id': str(service_panel_1_without_refill.id),
            'refill_type': 1,  # BY_PROVIDER - should be reset when provider refill is disabled
            'refill_days': 30,
            'auto_refill': 0,
            'auto_rate': 0,
            'auto_min': 0,
            'auto_max': 0,
            'auto_increment': 0,
            'provider_min': service_panel_1_without_refill.min,
            'provider_max': service_panel_1_without_refill.max,
            'provider_increment': service_panel_1_without_refill.increment,
            'provider_notify': 0,
        }
    )
    relation = PanelServicesRelation(
        id=0,
        panel_id=panel__panel_2.id,
        service_id=service.id,
        parent_panel_id=panel__panel_1.id,
        parent_provider_id=panel__panel_1_provider.provider_id,
        parent_service_id=service_panel_1_without_refill.id,
        parent_provider_type=panel__panel_1_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def converter(connection):
    return RateConverter(connection=connection, cache=LRUCache(maxsize=1))

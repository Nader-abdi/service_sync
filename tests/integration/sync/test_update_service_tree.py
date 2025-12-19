from decimal import Decimal
import pytest
from cachetools import LRUCache
from sqlalchemy import text

from components.models.kafka import PanelServiceUpdateEvent
from components.models.panels import PanelServicesRelation
from components.repositories.panels import PanelsRepository
from components.repositories.service_updates import ServiceUpdatesRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.repositories.users import UsersRepository
from components.services.service_sync import ServiceSync
from components.repositories.service_relations import PanelServicesRelationsRepository
from tests.helpers.data import create_service, save_relation
from tests.integration.conftest import connection_postgresql, panel_2_as_user_of_panel_1


@pytest.fixture
def service_panel_1_resells_service_panel_2_fixed_rate(
        panel__panel_1,
        panel__panel_2_provider,
        panel_2_as_provider_to_panel_1,
        service_panel_2_fixed_rate,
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
            'provider_id': panel__panel_2_provider.provider_id,
            'provider_service_id': service_panel_2_fixed_rate.id,
        }
    )
    relation = PanelServicesRelation(
        id=1,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=panel__panel_2_provider.panel_id,
        parent_provider_id=panel__panel_2_provider.provider_id,
        parent_service_id=service_panel_2_fixed_rate.id,
        parent_provider_type=panel__panel_2_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def service_panel_1_resells_service_panel_2_no_changes(
        panel__panel_1,
        panel__panel_2_provider,
        panel_2_as_provider_to_panel_1,
        service_panel_2_no_changes,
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
            'provider_id': panel__panel_2_provider.provider_id,
            'provider_service_id': service_panel_2_no_changes.id,
        }
    )
    relation = PanelServicesRelation(
        id=1,
        panel_id=panel__panel_1.id,
        service_id=service.id,
        parent_panel_id=panel__panel_2_provider.panel_id,
        parent_provider_id=panel__panel_2_provider.provider_id,
        parent_service_id=service_panel_2_no_changes.id,
        parent_provider_type=panel__panel_2_provider.type,
    )
    save_relation(
        relation,
        connection_postgresql,
    )
    return service


@pytest.fixture
def services_repo(connection):
    return ServicesRepository(connection)

@pytest.fixture
def sync_service(
        converter,
        connection,
        services_repo,
        connection_postgresql,
):
    tree_repo = PanelServicesRelationsRepository(connection_postgresql)
    panels_repo = PanelsRepository(connection, LRUCache(maxsize=100))
    users_repo = UsersRepository(connection)
    sync_log_repo = SyncLogRepository(connection)
    service_updates_repo = ServiceUpdatesRepository(connection)
    sync_service = ServiceSync(
        tree_repo,
        panels_repo,
        services_repo,
        users_repo,
        sync_log_repo,
        service_updates_repo,
        converter,
    )
    return sync_service


def test_update_services_in_tree(
        panel__panel_1,
        panel__panel_2,
        service_panel_1_basic,
        service_panel_2_fixed_rate,
        service_panel_2_no_changes,
        service_panel_1_resells_service_panel_2_fixed_rate,
        service_panel_1_resells_service_panel_2_no_changes,
        category_panel_1,
        category_panel_2,
        sync_service,
        services_repo,
        connection_postgresql,
        connection,
        converter,
):
    """
    Testcase services represent following structure:
    (panel id=1, service id=1)  – root service
        (panel id=2, service id=1)  – child service to update
            (panel id=1, service id=2)  – child service to update
        (panel id=2, service id=2)  – child service which should not be updated
            (panel id=1, service id=3)  – child service which should not be updated
    """
    event = PanelServiceUpdateEvent(
        panel_id=panel__panel_1.id,
        service_id=service_panel_1_basic.id,
    )

    pre_update_service = services_repo.get_service(
        panel__panel_1.db,
        service_panel_1_resells_service_panel_2_fixed_rate.id,
    )
    assert pre_update_service.price == Decimal('100.00')

    sync_service.process_update_service_event(event)

    updated_service = services_repo.get_service(
        panel__panel_1.db,
        service_panel_1_resells_service_panel_2_fixed_rate.id,
    )
    assert updated_service.price == Decimal('101.00')


def test_update_services_in_tree_by_user_id(
        panel__panel_1,
        panel__panel_2,
        panel__panel_1_provider,
        panel_2_as_user_of_panel_1,
        service_panel_1_basic,
        service_panel_2_fixed_rate,
        service_panel_2_no_changes,
        service_panel_1_resells_service_panel_2_fixed_rate,
        service_panel_1_resells_service_panel_2_no_changes,
        category_panel_1,
        category_panel_2,
        sync_service,
        services_repo,
        connection_postgresql,
        connection,
        converter,
):
    """
    Testcase services represent following structure:
    (panel id=1, service id=1)  – root service
        (panel id=2, service id=1)  – child service to update
            (panel id=1, service id=2)  – child service to update
        (panel id=2, service id=2)  – child service which should not be updated
            (panel id=1, service id=3)  – child service which should not be updated
    """
    event = PanelServiceUpdateEvent(
        panel_id=panel__panel_1.id,
        service_id=0,
        user_id=panel_2_as_user_of_panel_1["id"],
        provider_id=panel__panel_1_provider.provider_id,
    )

    pre_update_service = services_repo.get_service(
        panel__panel_1.db,
        service_panel_1_resells_service_panel_2_fixed_rate.id,
    )
    assert pre_update_service.price == Decimal('100.00')

    sync_service.process_update_service_event(event)

    updated_service = services_repo.get_service(
        panel__panel_1.db,
        service_panel_1_resells_service_panel_2_fixed_rate.id,
    )
    assert updated_service.price == Decimal('101.00')

def test_get_service_tree_with_no_children(
        panel__panel_1,
        panel__panel_2,
        service_panel_1_resells_service_panel_2_no_changes,
        category_panel_1,
        category_panel_2,
        connection_postgresql,
        connection,
        converter,
):
    tree_repo = PanelServicesRelationsRepository(connection_postgresql)

    tree = tree_repo.get_service_tree(
        panel__panel_1.id, service_panel_1_resells_service_panel_2_no_changes.id
    )
    iterations = 0
    for _ in tree:
        iterations +=1

    assert iterations == 1
    assert len(tree.nodes) == 1
    assert len(tree.root.children) == 0

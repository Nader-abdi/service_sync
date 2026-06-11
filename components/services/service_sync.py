import logging
import time
from decimal import Decimal
from typing import Any

from confluent_kafka import Producer
from ddtrace import tracer
from sqlalchemy.exc import NoResultFound

from components.models.kafka import KafkaTopics, PanelServiceUpdateEvent
from components.models.panel import Category, Service, User
from components.models.panel.service import BaseService, ServiceCancelType, ServiceProviderNotify, ServiceRefillType
from components.models.panel.sync_log import SyncLogReason
from components.models.panels import AdditionalServices, InternalProviderInfo, Panel
from components.models.service_relations_tree import ServiceNode, ServiceTree
from components.repositories.discounts import UserDiscountRepository
from components.repositories.panels import PanelsRepository
from components.repositories.service_relations import PanelServicesRelationsRepository, ServiceTreeNotFound
from components.repositories.service_updates import ServiceUpdatesRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.repositories.users import UsersRepository
from components.services.converter import RateConverter
from components.services.service_price_calculator import ServicePriceCalculator
from components.services.service_updates_logs import ServiceUpdatesLogsService
from config import DD_SERVICE


class ServiceSync:
    def __init__(
        self,
        tree_repo: PanelServicesRelationsRepository,
        panels_repo: PanelsRepository,
        services_repo: ServicesRepository,
        users_repo: UsersRepository,
        sync_log_repo: SyncLogRepository,
        service_updates_repo: ServiceUpdatesRepository,
        converter: RateConverter,
        producer: Producer,
    ) -> None:
        self.tree_repo = tree_repo
        self.panels_repo = panels_repo
        self.services_repo = services_repo
        self.users_repo = users_repo
        self.sync_log_repo = sync_log_repo
        self.service_updates_repo = service_updates_repo
        self.converter = converter
        self.producer = producer


    @staticmethod
    def get_provider_rate(
            user_discount_repo: UserDiscountRepository,
            provider_service: Service,
    ) -> Decimal:
        return ServicePriceCalculator.calculate_price_rounded(
            provider_service.price,
            user_discount_repo.get_custom_rate(provider_service.id),
            user_discount_repo.get_user_discount(),
            user_discount_repo.get_user_level_discount(),
        )

    @staticmethod
    def get_provider_service_status(
            service: BaseService,
            category: Category | None = None,
    ) -> bool:
        if (category is not None and category.act == 0) or service.deleted:
            status = False
        else:
            status = bool(service.act)
        return status

    @staticmethod
    def should_sync_cancel(panel_service: Service, provider_service: Service) -> bool:
        return panel_service.auto_cancel == 1 or provider_service.cancel == ServiceCancelType.OFF

    @staticmethod
    def should_sync_refill(panel_service: Service, provider_service: Service) -> bool:
        return panel_service.auto_refill == 1

    @classmethod
    def resolve_service_status(
        cls,
        user: User,
        provider: AdditionalServices | InternalProviderInfo,
        provider_service: BaseService,
        provider_category: Category | None,
        panel_service: BaseService,
    ) -> int:
        if provider.service_auto_status == 1 and panel_service.auto_status == 1:
            if provider_service.hidden_for_users == 1 and user.allow_hidden_services != 1:
                status = 0
            else:
                status = int(cls.get_provider_service_status(provider_service, provider_category))
        else:
            status = panel_service.act
        return status

    @classmethod
    def is_update_required(
        cls,
        user: User,
        panel: Panel,
        service: Service,
        provider: AdditionalServices,
        provider_category: Category | None,
        provider_service: Service,
        provider_rate: Decimal,
        provider_rate_converted: Decimal,
        currency_converted: bool,
    ) -> bool:
        """
        Check if service attributes are different from provider service.
        """
        notify = ServiceProviderNotify.OFF if provider_service.act else ServiceProviderNotify.ON
        min_ = provider_service.min if service.auto_min else service.min
        max_ = provider_service.max if service.auto_max else service.max
        cancel = (
            provider_service.cancel
            if cls.should_sync_cancel(service, provider_service)
            else service.cancel
        )
        increment = provider_service.increment if service.auto_increment else service.increment
        if service.auto_rate and provider.service_auto_rate:
            rate = ServicePriceCalculator.calculate_auto_price(
                provider_rate_converted,
                service.auto_rate_fixed or Decimal(0),
                service.auto_rate_percent or 0,
                panel.service_auto_rate_format,
            )
        else:
            rate = service.price

        status = cls.resolve_service_status(user, provider, provider_service, provider_category, service)

        if (
            service.provider_min == provider_service.min
            and service.provider_max == provider_service.max
            and service.provider_increment == provider_service.increment
            and service.provider_rate == provider_rate
            and service.provider_notify == notify
            and service.provider_rate_converted == (provider_rate_converted if currency_converted else None)
            and service.min == min_
            and service.max == max_
            and service.cancel == cancel
            and service.increment == increment
            and service.price == rate
            and service.act == status
        ):
            if cls.should_sync_refill(service, provider_service):
                expected_refill_type = (
                    ServiceRefillType.BY_PROVIDER
                    if provider_service.refill_type != ServiceRefillType.OFF
                    else ServiceRefillType.OFF
                )
                if service.refill_type != expected_refill_type:
                    return True
                if (
                    expected_refill_type == ServiceRefillType.BY_PROVIDER
                    and service.refill_days != provider_service.refill_days
                ):
                    return True
                return False
            else:
                if service.refill_type != ServiceRefillType.BY_PROVIDER:
                    return False
                elif service.refill_days == provider_service.refill_days:
                    return False
        return True

    def prepare_update_fields(
            self,
            user: User,
            panel: Panel,
            panel_service: Service,
            provider_service: Service,
            provider_category: Category | None,
            provider: AdditionalServices,
            provider_rate: Decimal,
            provider_rate_converted: Decimal,
            currency_converted: bool = False,
    ) -> dict[str, Any]:
        """
        Prepare update fields for service based on enabled sync options.
        """

        provider_service_status = self.get_provider_service_status(provider_service, provider_category)
        if provider_service_status:
            notify = ServiceProviderNotify.OFF
        else:
            notify = ServiceProviderNotify.ON

        update_fields = {
            "provider_rate": provider_rate,
            "provider_min": provider_service.min,
            "provider_max": provider_service.max,
            "provider_increment": provider_service.increment,
            "provider_notify": notify,
            "provider_rate_converted": provider_rate_converted if currency_converted else None,
            "increment": provider_service.increment,
        }

        if panel_service.auto_min == 1:
            update_fields["min"] = provider_service.min
        if panel_service.auto_max == 1:
            update_fields["max"] = provider_service.max
        if self.should_sync_cancel(panel_service, provider_service):
            update_fields["cancel"] = provider_service.cancel
        if panel_service.auto_increment == 1:
            update_fields["increment"] = provider_service.increment
        if self.should_sync_refill(panel_service, provider_service):
            if provider_service.refill_type != ServiceRefillType.OFF:
                update_fields["refill_type"] = ServiceRefillType.BY_PROVIDER
                update_fields["refill_days"] = provider_service.refill_days
            else:
                update_fields["refill_type"] = ServiceRefillType.OFF
        else:
            if (
                provider_service.refill_type == ServiceRefillType.OFF
                and panel_service.refill_type == ServiceRefillType.BY_PROVIDER
            ):
                update_fields["refill_type"] = ServiceRefillType.OFF
            if panel_service.refill_type == ServiceRefillType.BY_PROVIDER:
                update_fields["refill_days"] = provider_service.refill_days

        act = self.resolve_service_status(user, provider, provider_service, provider_category, panel_service)
        if act != panel_service.act:
            update_fields["act"] = act

        if provider.service_auto_rate == 1 and panel_service.auto_rate:
            price = ServicePriceCalculator.calculate_auto_price(
                provider_rate_converted,
                panel_service.auto_rate_fixed or Decimal(0),
                panel_service.auto_rate_percent or 0,
                panel.service_auto_rate_format,
            )
            update_fields["price"] = price

        return update_fields

    def update_dependent_service(
            self,
            user: User,
            panel: Panel,
            panel_service: Service,
            provider_panel: Panel,
            provider: AdditionalServices,
            provider_category: Category | None,
            provider_service: Service,
            event_created_at: int = 0
    ) -> bool:
        user_discount_repo = self.users_repo.get_user_discount_repo(
            provider_panel.id,
            provider_panel.db,
            user,
        )
        provider_rate = self.get_provider_rate(user_discount_repo, provider_service)
        if provider_panel.currency_code == panel.currency_code:
            provider_rate_converted = provider_rate
            currency_converted = False
        else:
            provider_rate_converted = self.converter.get_and_convert(
                provider_panel.currency_code,
                panel.currency_code,
                provider_rate,
            )
            currency_converted = True

        update_required = self.is_update_required(
            user,
            panel,
            panel_service,
            provider,
            provider_category,
            provider_service,
            provider_rate,
            provider_rate_converted,
            currency_converted,
        )
        if not update_required:
            return False

        update_fields = self.prepare_update_fields(
            user,
            panel,
            panel_service,
            provider_service,
            provider_category,
            provider,
            provider_rate,
            provider_rate_converted,
            currency_converted,
        )
        self.services_repo.update_service(panel.db, panel_service.id, update_fields)
        panel_service_after_update = self.services_repo.get_service(panel.db, panel_service.id)

        service_updates_log_service = ServiceUpdatesLogsService(self.panels_repo, self.service_updates_repo)
        service_updates_log_service.log_panel_service_updates(panel, panel_service, panel_service_after_update)

        try:
            self.sync_log_repo.log_service_update(
                panel,
                provider,
                provider_service,
                panel_service,
                panel_service_after_update,
                SyncLogReason.PYTHON_SYNC_SERVICES,
                processing_time=time.time() - (event_created_at / 1000),
            )
        except Exception as e:
            logging.exception(e)
        return True

    def update_services_in_tree(
            self,
            tree: ServiceTree,
            full_update: bool = False,
            event_created_at: int = 0
    ) -> None:
        """
        Propagate root service state to all dependent services in the tree.
        """
        logging.info(
            f'Updating services in tree for panel {tree.root.relation.panel_id}, service {tree.root.relation.service_id}'
        )

        skipped_nodes: set[ServiceNode] = set()

        logging.info(f'Tree:\n{tree}')
        for node in tree:
            self.update_service_node(tree, node, skipped_nodes, full_update, event_created_at)

    @tracer.wrap(
        "service-node-update",
        service=DD_SERVICE,
    )
    def update_service_node(
            self,
            tree: ServiceTree,
            node: ServiceNode,
            skipped_nodes: set[ServiceNode],
            full_update: bool = False,
            event_created_at: int = 0
    ) -> None:
        if node is tree.root:
            # skip first node
            return

        if node.parent and node.parent in skipped_nodes:
            skipped_nodes.add(node)

        if node in skipped_nodes:
            return

        panel = self.panels_repo.get_panel(node.relation.panel_id)
        if not self.panels_repo.is_panel_active(panel):
            logging.info(
                "Skipping child services of service %s in panel %s: panel is not active",
                node.relation.service_id,
                panel.site,
            )
            skipped_nodes.add(node)
            return

        try:
            panel_service = self.services_repo.get_service(panel.db, node.relation.service_id)
        except NoResultFound:
            logging.error("Service is not found in panel's database: %s", node)
            skipped_nodes.add(node)
            return

        if (
                node.relation.parent_panel_id is None
                or node.relation.parent_provider_id is None
                or node.relation.parent_service_id is None
        ):
            raise ValueError("Child node must have parent_panel_id, parent_provider_id and parent_service_id.")

        provider_panel = self.panels_repo.get_panel(node.relation.parent_panel_id)
        provider = self.panels_repo.get_provider(node.relation.parent_provider_id)
        provider_service = self.services_repo.get_service(provider_panel.db, node.relation.parent_service_id)

        if (
                panel_service.provider_id != provider.provider_id
                or panel_service.provider_service_id != str(provider_service.id)
        ):
            logging.error('Provider or service ID mismatch, skipping node and its children: %s', node)
            skipped_nodes.add(node)
            return

        if provider_service.cid:
            provider_category = self.services_repo.get_category(provider_panel.db, provider_service.cid)
        else:
            provider_category = None

        provider_key = self.panels_repo.get_panel_users_key(panel.id, provider.provider_id).get(provider.provider_id)
        user = self.users_repo.get_user_by_apikey_encoded(provider_key, provider_panel.db)

        if user is None:
            skipped_nodes.add(node)
            logging.info('User not found, skipping node and its children')
            return

        is_updated = self.update_dependent_service(
            user,
            panel,
            panel_service,
            provider_panel,
            provider,
            provider_category,
            provider_service,
            event_created_at
        )

        if not is_updated:
            # cut tree to skip branches with no updates
            logging.info('No updates required for service %s in panel %s', panel_service.id, panel.site)
            if not full_update:
                skipped_nodes.add(node)
                logging.info(
                    "Skipping child services of service %s in panel %s: parent service is not updated",
                    panel_service.id,
                    panel.site,
                )
            return
        else:
            logging.info('Updated service %s in panel %s', panel_service.id, panel.site)

    def process_update_service_event(self, event: PanelServiceUpdateEvent, full_update: bool = False) -> None:

        if event.service_id:
            try:
                tree = self.tree_repo.get_service_tree(event.panel_id, event.service_id)
            except ServiceTreeNotFound as e:
                root_panel = self.panels_repo.get_panel(event.panel_id)
                root_service = self.services_repo.get_service(root_panel.db, event.service_id)
                if not root_service.deleted:
                    raise e
                else:
                    logging.warning(f"Attempt to sync children of deleted service, skipping task: {e}")
                    return
            self.update_services_in_tree(
                tree=tree,
                full_update=full_update,
                event_created_at=event.task_created_at
            )

        elif event.user_id and event.provider_id:
            # find all services that user resells and create single event for each one
            # user_id can be associated with multiple buying panels if they share same apikey!
            user_panels = self.panels_repo.get_panels_by_provider_user_id(event.provider_id, event.user_id)
            user_panels_to_provider_relations = self.tree_repo.get_all_user_provider_relations(
                [panel.id for panel in user_panels],
                event.panel_id,
            )

            unique_services = {relation.parent_service_id for relation in user_panels_to_provider_relations}

            if any(parent_service_id is None for parent_service_id in unique_services):
                raise ValueError("Value NULL for parent_service_id is unexpected at this place.")

            for parent_service_id in unique_services:
                self.producer.produce(
                    KafkaTopics.PANEL_SERVICE_UPDATES,
                    PanelServiceUpdateEvent(
                        panel_id=event.panel_id,
                        user_id=event.user_id,
                        provider_id=event.provider_id,
                        service_id=parent_service_id,
                        type=event.type,
                    ).model_dump_json(),
                )
            return
        else:
            raise ValueError("Either service_id or user_id and provider_id must be set for sync to run.")

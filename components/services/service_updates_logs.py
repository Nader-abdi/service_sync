import time

from components.enums import PanelDefaultModules
from components.models.panel import Service
from components.models.panel.service_updates import ServiceUpdate, ServiceUpdateType
from components.models.panels import Panel
from components.repositories.panels import PanelsRepository
from components.repositories.service_updates import ServiceUpdatesRepository


class ServiceUpdatesLogsService:
    def __init__(
            self,
            panels_repo: PanelsRepository,
            service_updates_repo: ServiceUpdatesRepository,
    ) -> None:
        self.panels_repo = panels_repo
        self.service_updates_repo = service_updates_repo

    def log_panel_service_updates(self, panel: Panel, panel_service: Service, panel_service_after_update: Service) -> None:
        if not self.panels_repo.is_module_enabled(panel.id, PanelDefaultModules.UPDATES):
            # Skip writing if module is not enabled
            return
        if not panel_service.act and not panel_service_after_update.act:
            # Skip writing updates for disabled services
            return
        if panel_service.act == panel_service_after_update.act and panel_service.price == panel_service.price:
            # Skip writing if nor activity not prices are changed
            return

        if panel_service.act != panel_service_after_update.act:
            self.service_updates_repo.add_service_update_records(
                panel.db,
                ServiceUpdate(
                    service_id=panel_service_after_update.id,
                    type=(
                        ServiceUpdateType.SERVICE_ENABLED
                        if panel_service_after_update.act
                        else ServiceUpdateType.SERVICE_DISABLE
                    ),
                    created_at=int(time.time()),
                ),
            )

        if not panel_service_after_update.act:
            # Skip writing price updates if activity changed to
            return

        if panel_service.price != panel_service_after_update.price:
            self.service_updates_repo.add_service_update_records(
                panel.db,
                ServiceUpdate(
                    service_id=panel_service_after_update.id,
                    previous=str(panel_service.price),
                    current=str(panel_service_after_update.price),
                    type=(
                        ServiceUpdateType.RATE_INCREASED
                        if panel_service_after_update.price > panel_service.price
                        else ServiceUpdateType.RATE_DECREASED
                    ),
                    created_at=int(time.time()),
                ),
            )

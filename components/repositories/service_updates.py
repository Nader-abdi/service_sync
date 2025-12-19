
from sqlalchemy import Connection, text

from components.models.panel.service_updates import ServiceUpdate


class ServiceUpdatesRepository:
    def __init__(
        self,
        connection: Connection,
    ):
        self.connection = connection

    def add_service_update_records(
            self,
            panel_db: str,
            service_update: ServiceUpdate,
    ) -> None:
        query = f"""
        INSERT INTO {panel_db}.services_updates (service_id, admin_id, type, previous, current, is_active, created_at)
        VALUES (:service_id, :admin_id, :type, :previous, :current, :is_active, :created_at);
        """

        self.connection.execute(
            text(query),
            service_update.model_dump(),
        )

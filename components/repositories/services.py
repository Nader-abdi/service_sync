from typing import Any

from sqlalchemy import Connection, text

from components.models.panel import Category, Service


class ServicesRepository:
    def __init__(
            self,
            connection: Connection,
    ):
        self.connection = connection

    def get_service(self, panel_db: str, service_id: int) -> Service:
        query = f"""
            SELECT * FROM {panel_db}.services WHERE id = :service_id
            """
        result = (
            self.connection.execute(
                text(query),
                {"service_id": service_id},
            )
            .mappings()
            .one()
        )
        return Service.model_validate(result)

    def get_category(self, panel_db: str, category_id: int) -> Category:
        query = f"""
        SELECT * FROM {panel_db}.category WHERE id = :category_id
        """
        result = (
            self.connection.execute(
                text(query),
                {"category_id": category_id},
            )
            .mappings()
            .one()
        )
        return Category.model_validate(result)

    def update_service(
            self,
            panel_db: str,
            service_id: int,
            update_fields: dict[str, Any],
    ) -> None:
        """
        Update a service with the given fields.
        :param panel_db: The database name.
        :param service_id: The ID of the service to update.
        :param update_fields: A dictionary of column names and their new values.
        """
        if not update_fields:
            raise ValueError("No fields provided for update.")

        set_clause = ", ".join(f"`{key}` = :{key}" for key in update_fields.keys())
        update_sql = f"""
        UPDATE {panel_db}.services
        SET {set_clause}
        WHERE id = :id;
        """

        bind_params = update_fields | {"id": service_id}

        self.connection.execute(text(update_sql), bind_params)

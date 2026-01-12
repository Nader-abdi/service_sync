from sqlalchemy import Connection, text

from components.models.panels import PanelServicesRelation, PanelServicesRelationDepth
from components.models.service_relations_tree import ServiceTree

TREE_QUERY = """
WITH RECURSIVE services_tree AS (
    -- Anchor member: Start with the provided panel_id and service_id
    SELECT
        id,
        panel_id,
        service_id,
        ARRAY[id] AS visited_ids, -- Save visited ids to avoid cycles
        0 AS depth -- Root level starts at depth 0
    FROM panel_services_relations
    WHERE panel_id = :panel_id AND service_id = :service_id

    UNION ALL

    -- Recursive member: Find child services linked to the current level
    SELECT
        psr.id,
        psr.panel_id,
        psr.service_id,
        st.visited_ids || psr.id AS visited_ids,
        st.depth + 1 AS depth -- Increment depth for each level
    FROM panel_services_relations psr
    INNER JOIN services_tree st
    ON psr.parent_panel_id = st.panel_id AND psr.parent_service_id = st.service_id
    WHERE NOT psr.id = ANY(st.visited_ids)
)
SELECT panel_services_relations.*, st.depth
FROM panel_services_relations
INNER JOIN services_tree st
ON panel_services_relations.id = st.id
ORDER BY st.depth, st.id
FOR NO KEY UPDATE;
"""


class ServiceTreeNotFound(ValueError):
    pass


class PanelServicesRelationsRepository:
    def __init__(self, connection: Connection):
        self.connection = connection

    def get_service_tree_rows(
            self,
            panel_id: int,
            service_id: int,
    ) -> list[PanelServicesRelationDepth]:
        """
        Get all services related to the given service_id and panel_id.
        """
        rows = self.connection.execute(
            text(TREE_QUERY),
            {'panel_id': panel_id, 'service_id': service_id},
        ).mappings().all()
        return [PanelServicesRelationDepth.model_validate(row) for row in rows]

    def get_service_tree(
        self,
        panel_id: int,
        service_id: int,
    ) -> ServiceTree:
        """
        Get the service tree for a given panel and service ID.

        :return: Root ServiceNode of the tree with all children attached.
        """
        rows = self.get_service_tree_rows(panel_id, service_id)
        if not rows:
            raise ServiceTreeNotFound(f"Service tree not found for ({panel_id=}, {service_id=})")
        tree = ServiceTree(rows)
        return tree

    def get_all_user_provider_relations(
            self,
            user_panel_ids: list[int],
            provider_panel_id: int,
    ) -> list[PanelServicesRelation]:
        query = """
        SELECT * FROM panel_services_relations
        WHERE panel_id = ANY(:panel_ids) AND parent_panel_id = :provider_panel_id
        ORDER BY panel_id, service_id
        """
        rows = self.connection.execute(
            text(query),
            {"panel_ids": user_panel_ids, "provider_panel_id": provider_panel_id},
        ).mappings().all()

        return [PanelServicesRelation.model_validate(row) for row in rows]

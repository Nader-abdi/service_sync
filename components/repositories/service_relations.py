
from sqlalchemy import Connection, text

from components.models.panels import PanelServicesRelationDepth
from components.models.service_relations_tree import ServiceTree

TREE_QUERY = """
WITH RECURSIVE services_tree AS (
    -- Anchor member: Start with the provided panel_id and service_id
    SELECT
        id,
        panel_id,
        service_id,
        parent_panel_id,
        parent_service_id,
        parent_provider_id,
        parent_provider_type,
        0 AS depth -- Root level starts at depth 0
    FROM panel_services_relations
    WHERE panel_id = :panel_id AND service_id = :service_id

    UNION ALL

    -- Recursive member: Find child services linked to the current level
    SELECT
        psr.id,
        psr.panel_id,
        psr.service_id,
        psr.parent_panel_id,
        psr.parent_service_id,
        psr.parent_provider_id,
        psr.parent_provider_type,
        st.depth + 1 AS depth -- Increment depth for each level
    FROM panel_services_relations psr
    INNER JOIN services_tree st
    ON psr.parent_panel_id = st.panel_id AND psr.parent_service_id = st.service_id
)
SELECT *
FROM services_tree
ORDER BY depth, parent_panel_id, parent_service_id
FOR UPDATE;
"""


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
        tree = ServiceTree(rows)
        return tree

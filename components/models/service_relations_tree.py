from typing import Iterator, Self

from components.models.panels import PanelServicesRelationDepth


class ServiceNode:
    parent: Self | None = None

    def __init__(
        self,
        relation: PanelServicesRelationDepth,
    ) -> None:
        self.relation = relation
        self.children: list[Self] = []

    def __repr__(self) -> str:
        return f"ServiceNode({self.relation})"

    def add_child(self, child_node: Self) -> None:
        if child_node.parent is not None:
            raise ValueError("Child node already has a parent.")
        if (
                (self.relation.service_id, self.relation.panel_id)
                !=
                (child_node.relation.parent_service_id, child_node.relation.parent_panel_id)
        ):
            raise ValueError("Child node does not match parent node.")
        self.children.append(child_node)
        child_node.parent = self

    def remove_child(self, child_node: Self) -> None:
        if child_node in self.children:
            self.children.remove(child_node)
            child_node.parent = None


class ServiceTree:
    nodes: dict[tuple[int, int], ServiceNode]  # key: (panel_id, service_id), easy access to all nodes
    root: ServiceNode

    def __init__(self, relations: list[PanelServicesRelationDepth]):
        self._build_from_relations(relations)

    def _build_from_relations(self, relations: list[PanelServicesRelationDepth]) -> None:
        """
        Build a tree structure from the given rows.
        :param relations: List of PanelServicesRelation objects.
        """

        self.root = ServiceNode(relations[0])
        self.nodes = {
            (self.root.relation.panel_id, self.root.relation.service_id): self.root
        }

        for relation in relations[1:]:
            node = ServiceNode(relation)
            if relation.parent_panel_id is None or relation.parent_service_id is None:
                raise ValueError("Child node must have parent_panel_id and parent_service_id.")
            parent_node = self.nodes[(relation.parent_panel_id, relation.parent_service_id)]
            parent_node.add_child(node)

            self.nodes[(relation.panel_id, relation.service_id)] = node

    def _depth_first_traversal(self, node: ServiceNode) -> Iterator[ServiceNode]:
        """
        Perform a depth-first traversal of the tree.
        :param node: The starting node for the traversal.
        :return: Iterator over ServiceNode objects.
        """
        yield node
        for child in node.children:
            yield from self._depth_first_traversal(child)

    def __iter__(self) -> Iterator[ServiceNode]:
        """
        Iterate through the tree in a depth-first manner.
        :return: Iterator over ServiceNode objects.
        """
        yield from self._depth_first_traversal(self.root)

    def __repr__(self) -> str:
        lines = []
        for node in self:
            lines.append(" " * node.relation.depth + str(node))
        return "\n".join(lines)

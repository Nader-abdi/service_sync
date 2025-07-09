from typing import Self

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

    def __hash__(self) -> int:
        return hash(self.relation)


class ServiceTree:
    nodes: dict[tuple[int, int], ServiceNode]  # key: (panel_id, service_id), easy access to all nodes
    root: ServiceNode

    def __init__(self, relations: list[PanelServicesRelationDepth]):
        self._build_from_relations(relations)
        self._depth_tree_traversal_stack: list[ServiceNode] = []

    @staticmethod
    def _validate_relations(relations: list[PanelServicesRelationDepth]) -> None:
        min_depth = min(relation.depth for relation in relations)
        if sum(1 for relation in relations if relation.depth == min_depth) > 1:
            raise ValueError("Multiple root nodes found.")

        for i, relation in enumerate(relations[1:], start=1):
            if relation.depth < relations[i - 1].depth:
                raise ValueError("Relations must be ordered by depth ascending.")

    def _build_from_relations(self, relations: list[PanelServicesRelationDepth]) -> None:
        """
        Build a tree structure from the given rows. Rows must be ordered by depth ascending.
        :param relations: List of PanelServicesRelation objects.
        """
        self._validate_relations(relations)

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

    def __iter__(self) -> Self:
        """
        Iterate through the tree in a depth-first manner.
        :return: Iterator over ServiceNode objects.
        """
        self._depth_tree_traversal_stack = [self.root]
        return self

    def __next__(self) -> ServiceNode:
        """
        Perform the next step in the depth-first traversal.
        :return: The next ServiceNode in the traversal.
        """
        if not self._depth_tree_traversal_stack:
            raise StopIteration
        current_node = self._depth_tree_traversal_stack.pop()
        self._depth_tree_traversal_stack.extend(reversed(current_node.children))
        return current_node


    def __repr__(self) -> str:
        lines = []
        for node in self:
            lines.append(" " * node.relation.depth + str(node))
        return "\n".join(lines)

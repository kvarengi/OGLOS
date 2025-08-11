from __future__ import annotations

from typing import Dict, Iterable, List, Tuple

from pydantic import BaseModel, Field

from .node import MeaningNode
from .relation import Relation
from .quaternion import MasnQuaternion


class MasnGraph(BaseModel):
    """In-memory MASN graph of meanings and relations."""

    nodes: Dict[str, MeaningNode] = Field(default_factory=dict)
    relations: List[Relation] = Field(default_factory=list)

    model_config = {
        "frozen": False,
        "extra": "forbid",
    }

    # Nodes
    def add_meaning(self, node: MeaningNode) -> MeaningNode:
        self.nodes[node.id] = node
        return node

    def create_meaning(
        self,
        label: str,
        quaternion: MasnQuaternion | Iterable[float] | None = None,
        attributes: Dict[str, object] | None = None,
    ) -> MeaningNode:
        q = (
            quaternion
            if isinstance(quaternion, MasnQuaternion)
            else MasnQuaternion.from_iterable(quaternion) if quaternion is not None
            else MasnQuaternion.identity()
        )
        node = MeaningNode.from_quaternion(label=label, quaternion=q, attributes=attributes or {})
        return self.add_meaning(node)

    def get(self, node_id: str) -> MeaningNode | None:
        return self.nodes.get(node_id)

    def find_by_label(self, label: str) -> List[MeaningNode]:
        return [n for n in self.nodes.values() if n.label == label]

    # Relations
    def relate(
        self,
        source_id: str,
        target_id: str,
        label: str = "related",
        weight: float = 1.0,
        transform: MasnQuaternion | None = None,
    ) -> Relation:
        rel = Relation(
            source_id=source_id,
            target_id=target_id,
            label=label,
            weight=weight,
            transform=transform.to_tuple() if transform else None,
        )
        self.relations.append(rel)
        return rel

    # Retrieval
    def nearest(self, query: MasnQuaternion | MeaningNode, top_k: int = 5) -> List[Tuple[MeaningNode, float]]:
        q = query.to_quaternion() if isinstance(query, MeaningNode) else query
        scored = [
            (node, abs(MasnQuaternion.from_iterable(node.vector).dot(q)))
            for node in self.nodes.values()
        ]
        scored.sort(key=lambda t: t[1], reverse=True)
        return scored[: max(0, top_k)]

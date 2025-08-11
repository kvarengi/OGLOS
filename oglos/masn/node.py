from __future__ import annotations

import uuid
from typing import Any, Dict, Tuple

from pydantic import BaseModel, Field

from .quaternion import MasnQuaternion


class MeaningNode(BaseModel):
    """A meaning atom stored as a unit quaternion with optional attributes."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    label: str
    vector: Tuple[float, float, float, float]
    attributes: Dict[str, Any] = Field(default_factory=dict)

    model_config = {
        "frozen": False,
        "extra": "forbid",
    }

    def to_quaternion(self) -> MasnQuaternion:
        return MasnQuaternion.from_iterable(self.vector)

    @classmethod
    def from_quaternion(
        cls,
        label: str,
        quaternion: MasnQuaternion,
        attributes: Dict[str, Any] | None = None,
    ) -> "MeaningNode":
        return cls(label=label, vector=quaternion.to_tuple(), attributes=attributes or {})

    def similarity(self, other: "MeaningNode") -> float:
        """Cosine-like similarity via absolute dot product on unit quaternions in S^3.

        Returns value in [0, 1]. Higher is more similar.
        """
        a = self.to_quaternion()
        b = other.to_quaternion()
        return abs(a.dot(b))

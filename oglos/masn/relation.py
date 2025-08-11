from __future__ import annotations

import uuid
from typing import Optional, Tuple

from pydantic import BaseModel, Field


class Relation(BaseModel):
    """Labeled edge between meanings, optionally with a transform quaternion."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_id: str
    target_id: str
    label: str = "related"
    weight: float = 1.0
    transform: Optional[Tuple[float, float, float, float]] = None

    model_config = {
        "frozen": False,
        "extra": "forbid",
    }

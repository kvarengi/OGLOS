from __future__ import annotations

import json
from pathlib import Path

from ..masn.graph import MasnGraph


class JsonMasnStore:
    """Simple JSON-backed persistence for MASN graphs."""

    def save(self, graph: MasnGraph, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = graph.model_dump()
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> MasnGraph:
        p = Path(path)
        data = json.loads(p.read_text(encoding="utf-8"))
        return MasnGraph.model_validate(data)

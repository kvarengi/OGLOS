from __future__ import annotations

import math
from typing import Dict, List, Tuple

from pydantic import BaseModel, Field

from .graph import MasnGraph
from .quaternion import MasnQuaternion


class ResonanceConfig(BaseModel):
    """Configuration for resonance-based retrieval on S^3.

    - harmonics: integer harmonics to evaluate resonance shells
    - sigma: angular spread (radians) controlling sharpness of resonance
    - weights: optional per-harmonic weights; if omitted, treated as 1.0
    - top_k_per_harmonic: if > 0, helper to build a resonance grid per harmonic
    """

    harmonics: List[int] = Field(default_factory=lambda: [1, 2, 3, 5, 8])
    sigma: float = 0.20  # radians
    weights: Dict[int, float] | None = None
    top_k_per_harmonic: int = 5

    def weight_for(self, harmonic: int) -> float:
        if not self.weights:
            return 1.0
        return float(self.weights.get(harmonic, 1.0))


def _target_angles_for_harmonic(harmonic: int) -> List[float]:
    """Generate target angular positions in [0, π] for a given harmonic.

    For unit quaternion geodesic distance δ ∈ [0, π], we use targets at k·π/h.
    """
    if harmonic <= 0:
        return []
    targets = [math.pi * k / harmonic for k in range(1, harmonic + 1)]
    # Deduplicate and ensure bounds
    unique = sorted({max(0.0, min(math.pi, t)) for t in targets})
    return unique


def _gaussian(x: float, mu: float, sigma: float) -> float:
    if sigma <= 0:
        return 1.0 if abs(x - mu) < 1e-12 else 0.0
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z)


def _harmonic_resonance(angle: float, harmonic: int, sigma: float) -> Tuple[float, float]:
    """Return (resonance_score, best_target) for a single harmonic.

    Uses the maximum Gaussian response over all target angles for that harmonic.
    """
    best_score = 0.0
    best_target = 0.0
    for target in _target_angles_for_harmonic(harmonic):
        s = _gaussian(angle, target, sigma)
        if s > best_score:
            best_score = s
            best_target = target
    return best_score, best_target


class ResonanceHit(BaseModel):
    node_id: str
    label: str
    angle: float
    total_score: float
    best_harmonic: int
    harmonic_scores: Dict[int, float]


def compute_resonance_field(
    graph: MasnGraph,
    satellite: MasnQuaternion,
    config: ResonanceConfig | None = None,
) -> List[ResonanceHit]:
    """Compute resonance scores of all nodes relative to a satellite quaternion.

    Returns hits sorted by total_score descending.
    """
    cfg = config or ResonanceConfig()
    hits: List[ResonanceHit] = []

    for node in graph.nodes.values():
        node_q = node.to_quaternion()
        angle = node_q.angular_distance(satellite)
        per_harmonic: Dict[int, float] = {}
        weighted: Dict[int, float] = {}

        for h in cfg.harmonics:
            score, _ = _harmonic_resonance(angle, h, cfg.sigma)
            per_harmonic[h] = score
            weighted[h] = score * cfg.weight_for(h)

        best_h = max(weighted, key=weighted.get) if weighted else 1
        total = sum(weighted.values())
        hits.append(
            ResonanceHit(
                node_id=node.id,
                label=node.label,
                angle=angle,
                total_score=total,
                best_harmonic=best_h,
                harmonic_scores=per_harmonic,
            )
        )

    hits.sort(key=lambda h: h.total_score, reverse=True)
    return hits


def resonance_grid(
    graph: MasnGraph,
    satellite: MasnQuaternion,
    config: ResonanceConfig | None = None,
) -> Dict[int, List[ResonanceHit]]:
    """Build a resonance grid: top-K hits per harmonic shell.

    Returns mapping: harmonic -> list of ResonanceHit sorted by harmonic score.
    """
    cfg = config or ResonanceConfig()
    field = compute_resonance_field(graph, satellite, cfg)

    by_h: Dict[int, List[Tuple[ResonanceHit, float]]] = {h: [] for h in cfg.harmonics}
    for hit in field:
        for h in cfg.harmonics:
            s = hit.harmonic_scores.get(h, 0.0)
            if s > 0.0:
                by_h[h].append((hit, s))

    grid: Dict[int, List[ResonanceHit]] = {}
    for h, pairs in by_h.items():
        pairs.sort(key=lambda p: p[1], reverse=True)
        top_n = max(0, cfg.top_k_per_harmonic)
        grid[h] = [hit for hit, _ in pairs[:top_n]]
    return grid

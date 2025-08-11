from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Dict

from .masn import (
    MasnGraph,
    MeaningNode,
    MasnQuaternion,
    ResonanceConfig,
    compute_resonance_field,
)
from .astro import nutation_quaternion
from .astro.epoch import to_years_from_j2000


def resonate_cmd() -> None:
    parser = argparse.ArgumentParser(description="Rank candidates by MASN resonance")
    parser.add_argument("graph_json", type=str, help="Path to stored graph JSON (from JsonMasnStore)")
    parser.add_argument("satellite", type=str, help="Satellite quaternion as JSON array [w,x,y,z]")
    parser.add_argument("--harmonics", type=str, default="1,2,3,5,8", help="Comma-separated harmonics")
    parser.add_argument("--sigma", type=float, default=0.2, help="Angular spread (radians)")
    parser.add_argument("--top", type=int, default=10, help="How many top hits to print")
    args = parser.parse_args()

    data = json.loads(Path(args.graph_json).read_text(encoding="utf-8"))
    graph = MasnGraph.model_validate(data)

    sat_list: List[float] = json.loads(args.satellite)
    sat = MasnQuaternion.from_iterable(sat_list)

    harmonics = [int(x) for x in args.harmonics.split(",") if x.strip()]
    cfg = ResonanceConfig(harmonics=harmonics, sigma=args.sigma)

    field = compute_resonance_field(graph, sat, cfg)
    for hit in field[: max(0, args.top)]:
        print(json.dumps({
            "node_id": hit.node_id,
            "label": hit.label,
            "angle": hit.angle,
            "total_score": hit.total_score,
            "best_harmonic": hit.best_harmonic,
        }, ensure_ascii=False))


def pr_template_cmd() -> None:
    parser = argparse.ArgumentParser(description="Generate a PR template for MASN resonance integration")
    parser.add_argument("output", type=str, help="Output path for PR template markdown")
    parser.add_argument("--project", type=str, default="Black Swan", help="Project name")
    parser.add_argument("--repo", type=str, default="", help="Target repository URL (optional)")
    args = parser.parse_args()

    content = f"""
# Integration PR — {args.project}

## Summary
This PR integrates MASN-based resonance discovery to align semantic primitives with your project's ontology.

## What
- Adds OGLOS MASN schema (quaternions for meanings, labeled relations)
- Introduces resonance retrieval (harmonic shells on S^3) to surface closest concepts
- Provides JSON import/export for interoperability

## Why
- To identify high-affinity concept mappings between our systems via quaternion resonances
- Improve semantic bridging with minimal coupling

## How
- Library: `oglos` (`pip install oglos`)
- Entry points:
  - `oglos-resonate <graph.json> "[w,x,y,z]" --harmonics 1,2,3,5,8 --sigma 0.2 --top 20`
- Data contract: meanings as unit quaternions; relations optional

## Checklist
- [ ] Provide your concept inventory as JSON (labels + unit quaternions)
- [ ] Run `oglos-resonate` with a designated satellite quaternion for alignment
- [ ] Review top-k matches and propose merges/mappings
- [ ] Add tests covering mapping invariants

{('Target repo: ' + args.repo) if args.repo else ''}
""".strip()

    Path(args.output).write_text(content, encoding="utf-8")
    print(f"Wrote PR template to {args.output}")


def nutation_cmd() -> None:
    parser = argparse.ArgumentParser(description="Generate nutation-based satellite quaternion and optional resonance")
    parser.add_argument("years", type=float, help="Years from epoch (e.g., J2000 = 0.0)")
    parser.add_argument("--graph_json", type=str, default="", help="Optional graph JSON to rank by resonance")
    parser.add_argument("--harmonics", type=str, default="1,2,3,5,8", help="Comma-separated harmonics")
    parser.add_argument("--sigma", type=float, default=0.2, help="Angular spread (radians)")
    parser.add_argument("--top", type=int, default=10, help="How many top hits to print if graph is provided")
    args = parser.parse_args()

    sat = nutation_quaternion(args.years)
    print(json.dumps({"satellite": list(sat.to_tuple())}))

    if args.graph_json:
        data = json.loads(Path(args.graph_json).read_text(encoding="utf-8"))
        graph = MasnGraph.model_validate(data)
        harmonics = [int(x) for x in args.harmonics.split(",") if x.strip()]
        cfg = ResonanceConfig(harmonics=harmonics, sigma=args.sigma)
        field = compute_resonance_field(graph, sat, cfg)
        for hit in field[: max(0, args.top)]:
            print(json.dumps({
                "node_id": hit.node_id,
                "label": hit.label,
                "angle": hit.angle,
                "total_score": hit.total_score,
                "best_harmonic": hit.best_harmonic,
            }, ensure_ascii=False))


def epoch_resonate_cmd() -> None:
    parser = argparse.ArgumentParser(description="Aggregate resonance over a historical year interval (astronomical years)")
    parser.add_argument("graph_json", type=str, help="Path to stored graph JSON (from JsonMasnStore)")
    parser.add_argument("start_year", type=float, help="Start astronomical year (e.g., -27 for 27 BCE)")
    parser.add_argument("end_year", type=float, help="End astronomical year (e.g., 476 for 476 CE)")
    parser.add_argument("--samples", type=int, default=24, help="Number of time samples across interval")
    parser.add_argument("--harmonics", type=str, default="1,2,3,5,8", help="Comma-separated harmonics")
    parser.add_argument("--sigma", type=float, default=0.2, help="Angular spread (radians)")
    parser.add_argument("--top", type=int, default=20, help="How many top aggregated hits to print")
    args = parser.parse_args()

    data = json.loads(Path(args.graph_json).read_text(encoding="utf-8"))
    graph = MasnGraph.model_validate(data)

    start, end = float(args.start_year), float(args.end_year)
    n = max(1, int(args.samples))
    step = 0.0 if n == 1 else (end - start) / (n - 1)

    harmonics = [int(x) for x in args.harmonics.split(",") if x.strip()]
    cfg = ResonanceConfig(harmonics=harmonics, sigma=args.sigma)

    totals: Dict[str, float] = {}
    labels: Dict[str, str] = {}

    for i in range(n):
        year = start + i * step
        t = to_years_from_j2000(year)
        sat = nutation_quaternion(t)
        field = compute_resonance_field(graph, sat, cfg)
        for hit in field:
            totals[hit.node_id] = totals.get(hit.node_id, 0.0) + float(hit.total_score)
            labels[hit.node_id] = hit.label

    aggregated = sorted(((node_id, score) for node_id, score in totals.items()), key=lambda x: x[1], reverse=True)

    for node_id, score in aggregated[: max(0, args.top)]:
        print(json.dumps({
            "node_id": node_id,
            "label": labels.get(node_id, ""),
            "aggregated_score": score,
            "interval": [start, end],
            "samples": n,
        }, ensure_ascii=False))

#!/usr/bin/env python3
"""
OGL Coordinates Core Module
Основной модуль системы с ОГЛ-координатами [3, w3b, oglos, ogle]

Author: Maestro Claude
Version: 0.01

Поддержка:
- Формат координат: OGL:layer/namespace:key
  • layer ∈ {3, w3b, oglos, ogle}
  • namespace: буквенно-цифровой идентификатор (например, finance, cloud, tg)
  • key: произвольный slug или путь с точками/слэшами
- Парсинг/валидация
- Нормализация/хеширование
- Векторные представления (bag-of-words + хеш) для базовой похожести
- Косинусная похожесть и расстояние Якарда по токенам
- CLI: parse, validate, vector, similar

Примеры:
  python core/ogl_coordinates.py parse OGL:3/finance:us4dt.treasury.process
  python core/ogl_coordinates.py similar OGL:w3b/tg:debug.console OGL:oglos/finance:exchange.rates
"""

import os
import sys
import re
import json
import hashlib
import math
from dataclasses import dataclass
from typing import Dict, Any, List, Tuple, Optional

OGL_LAYERS = {"3", "w3b", "oglos", "ogle"}
OGL_REGEX = re.compile(r"^OGL:(?P<layer>[A-Za-z0-9]+)/(?:\s*)?(?P<ns>[A-Za-z0-9_\-\.]+)/(?::)?(?P<key>[A-Za-z0-9_\-\.\//]+)$")

@dataclass(frozen=True)
class OGLCoordinate:
    layer: str
    namespace: str
    key: str

    def to_string(self) -> str:
        return f"OGL:{self.layer}/{self.namespace}:{self.key}"

    def normalize(self) -> "OGLCoordinate":
        return OGLCoordinate(
            layer=self.layer.lower(),
            namespace=self.namespace.lower(),
            key=self.key.strip().lower()
        )

    def hash(self) -> str:
        raw = self.normalize().to_string().encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def tokens(self) -> List[str]:
        parts = re.split(r"[\.:/\-_]", f"{self.layer}.{self.namespace}.{self.key}")
        return [p for p in parts if p]

# --- Parser / Validator ----------------------------------------------------

def parse(ogl_str: str) -> OGLCoordinate:
    if not isinstance(ogl_str, str):
        raise ValueError("OGL must be string")
    s = ogl_str.strip()
    m = OGL_REGEX.match(s)
    if not m:
        # try alt form OGL:layer/ns:key (with ':' mandatory)
        alt = re.match(r"^OGL:(?P<layer>[A-Za-z0-9]+)/(?P<ns>[A-Za-z0-9_\-\.]+):(?P<key>.+)$", s)
        if not alt:
            raise ValueError(f"Invalid OGL format: {ogl_str}")
        layer = alt.group("layer")
        ns = alt.group("ns")
        key = alt.group("key").strip()
    else:
        layer = m.group("layer")
        ns = m.group("ns")
        key = m.group("key").strip()
    coord = OGLCoordinate(layer=layer, namespace=ns, key=key)
    return coord

def validate(coord: OGLCoordinate) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if coord.layer.lower() not in OGL_LAYERS:
        errors.append(f"layer must be one of {sorted(OGL_LAYERS)}")
    if not re.match(r"^[a-zA-Z0-9_\-\.]+$", coord.namespace):
        errors.append("namespace contains invalid chars")
    if not re.match(r"^[A-Za-z0-9_\-\.\//]+$", coord.key):
        errors.append("key contains invalid chars")
    return (len(errors) == 0, errors)

# --- Vectorization / Similarity -------------------------------------------

def bow_vector(tokens: List[str]) -> Dict[str, float]:
    vec: Dict[str, float] = {}
    for t in tokens:
        vec[t] = vec.get(t, 0.0) + 1.0
    # L2 normalize
    norm = math.sqrt(sum(v*v for v in vec.values())) or 1.0
    for k in list(vec.keys()):
        vec[k] /= norm
    return vec

def cosine_sim(a: Dict[str, float], b: Dict[str, float]) -> float:
    common = set(a.keys()) & set(b.keys())
    return sum(a[t]*b[t] for t in common)

def jaccard(tokens_a: List[str], tokens_b: List[str]) -> float:
    sa, sb = set(tokens_a), set(tokens_b)
    if not sa and not sb:
        return 1.0
    return len(sa & sb) / float(len(sa | sb))

@dataclass
class OGLVector:
    coord: OGLCoordinate
    tokens: List[str]
    bow: Dict[str, float]
    hash_hex: str

    @classmethod
    def from_coord(cls, coord: OGLCoordinate) -> "OGLVector":
        toks = coord.normalize().tokens()
        return cls(coord=coord.normalize(), tokens=toks, bow=bow_vector(toks), hash_hex=coord.hash())

    def similarity(self, other: "OGLVector") -> Dict[str, float]:
        return {
            "cosine": cosine_sim(self.bow, other.bow),
            "jaccard": jaccard(self.tokens, other.tokens)
        }

# --- Integration hooks -----------------------------------------------------

def coord_for_module(module_path: str, layer: str = "3", namespace: str = "core") -> OGLCoordinate:
    slug = module_path.replace(os.sep, ".").rstrip(".py")
    return OGLCoordinate(layer=layer, namespace=namespace, key=slug)

def coord_for_service(service_name: str, layer: str = "w3b", namespace: str = "svc") -> OGLCoordinate:
    key = service_name.replace(" ", "_").lower()
    return OGLCoordinate(layer=layer, namespace=namespace, key=key)

# --- CLI -------------------------------------------------------------------

HELP = """
OGL Coordinates CLI
Usage:
  ogl parse <OGL>
  ogl validate <OGL>
  ogl vector <OGL>
  ogl similar <OGL1> <OGL2>
Examples:
  ogl parse OGL:3/finance:us4dt.treasury.process
  ogl similar OGL:w3b/tg:debug.console OGL:oglos/finance:exchange.rates
"""

def _cli_parse(args: List[str]):
    if len(args) < 1:
        print("error: provide OGL string")
        return 1
    coord = parse(args[0]).normalize()
    ok, errs = validate(coord)
    out = {
        "ogl": coord.to_string(),
        "valid": ok,
        "errors": errs,
        "hash": coord.hash(),
        "tokens": coord.tokens()
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0

def _cli_validate(args: List[str]):
    if len(args) < 1:
        print("error: provide OGL string")
        return 1
    coord = parse(args[0]).normalize()
    ok, errs = validate(coord)
    print(json.dumps({"valid": ok, "errors": errs}, ensure_ascii=False, indent=2))
    return 0 if ok else 2

def _cli_vector(args: List[str]):
    if len(args) < 1:
        print("error: provide OGL string")
        return 1
    v = OGLVector.from_coord(parse(args[0]).normalize())
    out = {
        "ogl": v.coord.to_string(),
        "hash": v.hash_hex,
        "tokens": v.tokens,
        "bow": v.bow,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0

def _cli_similar(args: List[str]):
    if len(args) < 2:
        print("error: provide two OGL strings")
        return 1
    v1 = OGLVector.from_coord(parse(args[0]).normalize())
    v2 = OGLVector.from_coord(parse(args[1]).normalize())
    sim = v1.similarity(v2)
    out = {
        "a": v1.coord.to_string(),
        "b": v2.coord.to_string(),
        "similarity": sim
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0

COMMANDS = {
    "parse": _cli_parse,
    "validate": _cli_validate,
    "vector": _cli_vector,
    "similar": _cli_similar,
}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(HELP)
        sys.exit(0)
    cmd = sys.argv[1]
    handler = COMMANDS.get(cmd)
    if not handler:
        print(HELP)
        sys.exit(1)
    sys.exit(handler(sys.argv[2:]))

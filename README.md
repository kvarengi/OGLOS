# OGLOS

OGLOS provides minimal MASN (Minimal Associative Semantic Network) primitives so neural systems can store and relate their "meanings" using quaternions.

### Install

```bash
pip install -e .
```

### Quick start

```python
from oglos.masn.quaternion import MasnQuaternion
from oglos.masn.node import MeaningNode
from oglos.masn.graph import MasnGraph
from oglos.store.json_store import JsonMasnStore

# Create meanings as unit quaternions
q_cat = MasnQuaternion(1, 0, 0, 0)
q_pet = MasnQuaternion(0.9239, 0.3827, 0, 0)  # example orientation

node_cat = MeaningNode.from_quaternion(label="cat", quaternion=q_cat)
node_pet = MeaningNode.from_quaternion(label="pet", quaternion=q_pet)

graph = MasnGraph()
graph.add_meaning(node_cat)
graph.add_meaning(node_pet)

# Relate meanings
relation = graph.relate(node_cat.id, node_pet.id, label="is_a")

# Retrieve nearest meanings
nearest = graph.nearest(node_cat.to_quaternion(), top_k=5)

# Save and load
store = JsonMasnStore()
store.save(graph, "masn.json")
loaded = store.load("masn.json")
```

### Resonance-based retrieval (Project "Black Swan")

You can model resonance shells around a virtual lunar satellite quaternion and score meanings by harmonic resonance:

```python
from oglos.masn import compute_resonance_field, resonance_grid, ResonanceConfig

satellite = MasnQuaternion(0.9808, 0.1951, 0, 0)
config = ResonanceConfig(harmonics=[1,2,3,5,8], sigma=0.2, top_k_per_harmonic=3)

field = compute_resonance_field(graph, satellite, config)
# Top overall by total resonance
print([(h.label, round(h.total_score,4)) for h in field[:5]])

# Grid: top-K per harmonic shell
grid = resonance_grid(graph, satellite, config)
print({h: [x.label for x in xs] for h, xs in grid.items()})
```

### Why quaternions?

Unit quaternions provide compact rotations in 4D hypersphere space; composition (`q1 * q2`) naturally models meaning transformation/composition.

### License

MIT

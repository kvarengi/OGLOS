from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple

from pyquaternion import Quaternion


@dataclass(frozen=True)
class MasnQuaternion:
    """Wrapper for a unit quaternion used to encode meanings.

    Always normalizes to ensure it lies on the unit 4D hypersphere.
    The internal component order is (w, x, y, z).
    """

    w: float
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        q = Quaternion(self.w, self.x, self.y, self.z).normalised
        object.__setattr__(self, "w", float(q.w))
        object.__setattr__(self, "x", float(q.x))
        object.__setattr__(self, "y", float(q.y))
        object.__setattr__(self, "z", float(q.z))

    @classmethod
    def from_iterable(cls, components: Iterable[float]) -> "MasnQuaternion":
        w, x, y, z = components
        return cls(float(w), float(x), float(y), float(z))

    @classmethod
    def identity(cls) -> "MasnQuaternion":
        return cls(1.0, 0.0, 0.0, 0.0)

    def to_tuple(self) -> Tuple[float, float, float, float]:
        return (self.w, self.x, self.y, self.z)

    def multiply(self, other: "MasnQuaternion") -> "MasnQuaternion":
        q1 = Quaternion(*self.to_tuple())
        q2 = Quaternion(*other.to_tuple())
        q = (q1 * q2).normalised
        return MasnQuaternion(q.w, q.x, q.y, q.z)

    def dot(self, other: "MasnQuaternion") -> float:
        return self.w * other.w + self.x * other.x + self.y * other.y + self.z * other.z

    def angular_distance(self, other: "MasnQuaternion") -> float:
        """Returns the shortest angular distance on S^3 in radians.

        For unit quaternions, the geodesic distance relates to the absolute dot product.
        """
        import math

        d = max(-1.0, min(1.0, abs(self.dot(other))))
        return 2.0 * math.acos(d)

    def __str__(self) -> str:
        return f"MasnQuaternion(w={self.w:.6f}, x={self.x:.6f}, y={self.y:.6f}, z={self.z:.6f})"

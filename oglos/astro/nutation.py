from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, List

from pyquaternion import Quaternion

from ..masn.quaternion import MasnQuaternion


@dataclass(frozen=True)
class NutationConfig:
    """Simplified nutation parameters.

    This models dominant 18.6-year lunar node regression term.
    Amplitudes are in arcseconds. Period is in years.
    phase_rad allows shifting the cycle.
    """

    amplitude_longitude_arcsec: float = 17.2  # Δψ
    amplitude_obliquity_arcsec: float = 9.2   # Δε
    period_years: float = 18.6
    phase_rad: float = 0.0

    def scale(self, factor: float) -> "NutationConfig":
        return NutationConfig(
            amplitude_longitude_arcsec=self.amplitude_longitude_arcsec * factor,
            amplitude_obliquity_arcsec=self.amplitude_obliquity_arcsec * factor,
            period_years=self.period_years,
            phase_rad=self.phase_rad,
        )


ARCSEC_TO_RAD = (math.pi / 648000.0)  # 1 arcsec = π / (180*3600)


def nutation_quaternion(years_from_epoch: float, config: NutationConfig | None = None) -> MasnQuaternion:
    """Return a quaternion approximating Earth's axis nutation at a given time.

    We compose small rotations: Rz(Δψ) then Rx(Δε).
    - Δψ(t) = Aψ * sin(ω t + φ)
    - Δε(t) = Aε * cos(ω t + φ)
    where ω = 2π / T.
    """

    cfg = config or NutationConfig()
    omega = 2.0 * math.pi / cfg.period_years
    phase = omega * years_from_epoch + cfg.phase_rad

    dpsi = cfg.amplitude_longitude_arcsec * math.sin(phase) * ARCSEC_TO_RAD
    deps = cfg.amplitude_obliquity_arcsec * math.cos(phase) * ARCSEC_TO_RAD

    # Build axis-angle rotations (radians)
    qz = Quaternion(axis=[0.0, 0.0, 1.0], angle=dpsi)
    qx = Quaternion(axis=[1.0, 0.0, 0.0], angle=deps)

    q = (qz * qx).normalised
    return MasnQuaternion(q.w, q.x, q.y, q.z)


def nutation_scan(
    years_from_epoch_start: float,
    years_from_epoch_end: float,
    num_samples: int,
    config: NutationConfig | None = None,
) -> List[MasnQuaternion]:
    """Generate a list of nutation quaternions sampled between two times."""
    if num_samples <= 1:
        return [nutation_quaternion(years_from_epoch_start, config)]
    step = (years_from_epoch_end - years_from_epoch_start) / (num_samples - 1)
    samples: List[MasnQuaternion] = []
    for i in range(num_samples):
        t = years_from_epoch_start + i * step
        samples.append(nutation_quaternion(t, config))
    return samples

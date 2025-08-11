from __future__ import annotations

"""Epoch utilities.

We use simple astronomical year numbering:
- CE years are positive (e.g., 1 CE = 1, 2000 CE = 2000)
- 1 BCE = 0, 2 BCE = -1, etc.

Conversion to years since J2000 (2000.0):
  years_from_j2000 = astronomical_year - 2000.0
"""

def to_years_from_j2000(astronomical_year: float) -> float:
    return float(astronomical_year) - 2000.0

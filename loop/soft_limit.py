"""Soft limits for the size or count of our OWN text (her rule no-petty-tests,
11 Dec 2026: "A count or size of our own text never fails a build; at most it
warns with 10%+ cushion. Hard limits only where an outside system or she set
the number.").

These never raise and never fail a test or validator. They print one
`SOFT LIMIT` warning when a value is within 10% of its limit or past it, so a
drift is seen without a red build. Hard limits (YouTube's numbers, a number she
set, a clip the code applies, a Rule 0 minimum) stay plain checks and never
come through here. The site's own length rule is site/scripts/floors.mjs.

Each returns True when it warned, so the helper's own test can prove it fires.
"""
from __future__ import annotations

import math
import sys

CUSHION = 0.1


def _warn(label: str, message: str) -> bool:
    print(f"SOFT LIMIT {label}: {message} (a warning, never a failure: "
          f"no-petty-tests)", file=sys.stderr)
    return True


def _measurable(value) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def soft_max(value, limit, label: str) -> bool:
    """Warn when `value` is within 10% of `limit` or past it."""
    if not _measurable(value):
        return _warn(label, f"could not be measured ({value!r})")
    if value > limit:
        return _warn(label, f"{value} is past the soft limit of {limit}")
    if value >= limit * (1 - CUSHION):
        return _warn(label, f"{value} is within 10% of the soft limit of {limit}")
    return False


def soft_min(value, floor, label: str) -> bool:
    """Warn when `value` is within 10% of `floor` or below it."""
    if not _measurable(value):
        return _warn(label, f"could not be measured ({value!r})")
    if value < floor:
        return _warn(label, f"{value} is below the soft floor of {floor}")
    if value <= floor * (1 + CUSHION):
        return _warn(label, f"{value} is within 10% of the soft floor of {floor}")
    return False

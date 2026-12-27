"""Pure-Python power unit conversion helpers (W / kW) for Smart Storage EMS."""

from collections.abc import Mapping
import math
from typing import Any

KW_UNITS: frozenset[str] = frozenset({"kw", "kilowatt", "kilowatts"})
W_UNITS: frozenset[str] = frozenset({"w", "watt", "watts"})
ENERGY_UNITS: frozenset[str] = frozenset({"wh", "kwh", "mwh"})
_UNAVAILABLE_STATES: frozenset[str] = frozenset({"", "unknown", "unavailable", "none"})
_LIST_UNIT_ATTR_KEYS: tuple[str, ...] = (
    "jednostka_listy",
    "list_unit",
    "unit_of_list",
    "vector_unit",
)


def _normalized_unit(attrs: Any) -> str | None:
    """Extract normalized lowercase unit_of_measurement string from a Mapping, or None."""
    if not isinstance(attrs, Mapping):
        return None
    raw_unit = attrs.get("unit_of_measurement")
    if not isinstance(raw_unit, str):
        return None
    norm = raw_unit.strip().lower()
    return norm or None


def get_list_unit(attrs: Any) -> str | None:
    """Extract normalized lowercase explicit list/vector unit attribute, or None."""
    if not isinstance(attrs, Mapping):
        return None
    for key in _LIST_UNIT_ATTR_KEYS:
        raw_unit = attrs.get(key)
        if isinstance(raw_unit, str):
            norm = raw_unit.strip().lower()
            if norm:
                return norm
    return None


def is_kw_unit(attrs: Any) -> bool:
    """Return True iff attrs is a Mapping whose unit_of_measurement is an exact kW unit."""
    unit = _normalized_unit(attrs)
    return unit in KW_UNITS if unit is not None else False


def get_power_unit_multiplier(attrs: Any) -> float:
    """Return 1000.0 for kW power sensors, 1.0 otherwise.

    Strictly checks Mapping attributes and exact KW_UNITS match (never substring match,
    so 'kWh' or 'PLN/kWh' can never be scaled; never infers kW from value magnitude).
    """
    return 1000.0 if is_kw_unit(attrs) else 1.0


def get_vector_power_unit_multiplier(attrs: Any) -> float:
    """Return 1000.0 if a forecast vector is in kW, 1.0 otherwise.

    Prefers an explicit list-unit attribute (e.g. 'jednostka_listy', 'list_unit')
    over the entity's main 'unit_of_measurement' (which may hold total forecast energy in kWh).
    """
    list_unit = get_list_unit(attrs)
    if list_unit is not None:
        return 1000.0 if list_unit in KW_UNITS else 1.0
    return get_power_unit_multiplier(attrs)


def power_state_to_watts(state: Any, default: float | None = None) -> float | None:
    """Convert an HA State object for a power sensor into Watts (auto-scaling kW -> W).

    Returns `default` untouched if state is missing, unavailable, bool, or non-finite.
    """
    if state is None:
        return default
    raw = getattr(state, "state", None)
    if raw is None or isinstance(raw, bool):
        return default
    if isinstance(raw, str) and raw.strip().lower() in _UNAVAILABLE_STATES:
        return default
    if not isinstance(raw, (int, float, str)):
        return default
    try:
        val = float(raw)
    except (ValueError, TypeError):
        return default
    if not math.isfinite(val):
        return default
    mult = get_power_unit_multiplier(getattr(state, "attributes", None))
    result = val * mult
    return result if math.isfinite(result) else default

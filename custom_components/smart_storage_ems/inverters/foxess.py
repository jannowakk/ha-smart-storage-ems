"""FoxESS Hybrid Inverter Driver (H1, H3, H3 Smart, AIO, KH) via FoxESS Modbus."""

from collections.abc import Mapping
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import logging
import math
from typing import Any

from homeassistant.core import HomeAssistant

from ..const import (
    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
    CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT,
    CONF_FOXESS_NUMBER_MIN_SOC,
    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
    CONF_FOXESS_SELECT_WORK_MODE,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Canonical FoxESS Work Modes in nathanmarlor/foxess_modbus
FOXESS_MODE_SELF_USE = "Self Use"
FOXESS_MODE_FEED_IN = "Feed-in First"
FOXESS_MODE_BACK_UP = "Back-up"
FOXESS_MODE_FORCE_CHARGE = "Force Charge"
FOXESS_MODE_FORCE_DISCHARGE = "Force Discharge"

# Ordered, immutable, lowercase option tuples (priority order preserved)
SELF_USE_OPTIONS: tuple[str, ...] = (
    "self use",
    "self_use",
    "self-use",
    "autoconsumption",
    "autokonsumpcja",
)
FEED_IN_OPTIONS: tuple[str, ...] = (
    "feed-in first",
    "feed_in_first",
    "feed in first",
    "feedin first",
    "feedin_first",
    "feed-in",
    "feed_in",
)
BACK_UP_OPTIONS: tuple[str, ...] = (
    "back-up",
    "back_up",
    "backup",
    "back up",
    "rezerwa",
)
FORCE_CHARGE_OPTIONS: tuple[str, ...] = (
    "force charge",
    "force_charge",
    "force-charge",
)
FORCE_DISCHARGE_OPTIONS: tuple[str, ...] = (
    "force discharge",
    "force_discharge",
    "force-discharge",
)

FORCE_CHARGE_MODE_OPTIONS: tuple[str, ...] = FORCE_CHARGE_OPTIONS + BACK_UP_OPTIONS
FORCE_EXPORT_MODE_OPTIONS: tuple[str, ...] = FORCE_DISCHARGE_OPTIONS + FEED_IN_OPTIONS

# Power deadbands expressed in Watts (converted per entity to W or kW)
FOXESS_POWER_DEADBAND_W = 50.0
FOXESS_ZERO_DEADBAND_W = 25.0
FOXESS_EXPORT_LIMIT_DEADBAND_W = 10.0

_UNAVAILABLE_STATES = frozenset({"", "unknown", "unavailable"})
_KW_UNITS = frozenset({"kw", "kilowatt", "kilowatts"})
_W_UNITS = frozenset({"w", "watt", "watts"})


def parse_finite_float(raw: Any) -> float | None:
    """Safely parse a scalar into a finite float, rejecting bools and non-scalars."""
    if raw is None or isinstance(raw, bool):
        return None
    if not isinstance(raw, (int, float, str)):
        return None
    try:
        val = float(raw)
    except (ValueError, TypeError):
        return None
    if not math.isfinite(val):
        return None
    return val


def detect_power_unit(attrs: Any) -> str | None:
    """Resolve power unit ('W' or 'kW') from entity attributes.

    Returns:
      - 'kW' or 'W' when recognized or safely inferred.
      - 'W' when attrs is not a Mapping (legacy MagicMock compatibility).
      - None when an explicit non-power or non-string unit (e.g. 'A', '%', 123, True) is present.
    """
    if not isinstance(attrs, Mapping):
        return "W"

    if "unit_of_measurement" in attrs:
        raw_unit = attrs.get("unit_of_measurement")
        if raw_unit is not None:
            if not isinstance(raw_unit, str):
                return None
            norm = raw_unit.strip().lower()
            if norm:
                if norm in _KW_UNITS:
                    return "kW"
                if norm in _W_UNITS:
                    return "W"
                return None

    max_val = parse_finite_float(attrs.get("max"))
    step_val = parse_finite_float(attrs.get("step"))
    if max_val is not None and 0.0 < max_val <= 100.0:
        _LOGGER.debug("FoxESS: inferred unit 'kW' from max=%s", max_val)
        return "kW"
    if step_val is not None and 0.0 < step_val < 1.0:
        _LOGGER.debug("FoxESS: inferred unit 'kW' from fractional step=%s", step_val)
        return "kW"
    return "W"


def get_number_bounds(attrs: Any) -> tuple[float | None, float | None, float | None]:
    """Extract (min_val, max_val, step) from entity attributes."""
    if not isinstance(attrs, Mapping):
        return (None, None, None)
    min_val = parse_finite_float(attrs.get("min"))
    max_val = parse_finite_float(attrs.get("max"))
    step = parse_finite_float(attrs.get("step"))
    if step is not None and step <= 0.0:
        step = None
    return (min_val, max_val, step)


def watts_to_unit(power_w: float, unit: str) -> float:
    """Convert power in Watts to the entity's native unit ('W' or 'kW')."""
    if unit == "kW":
        return float(Decimal(str(power_w)) / Decimal("1000"))
    return float(power_w)


def _step_decimals(val: float) -> int:
    """Determine decimal precision of a finite float (capped at 6)."""
    try:
        d = Decimal(str(val)).normalize()
        exp = d.as_tuple().exponent
        if isinstance(exp, int) and exp < 0:
            return min(-exp, 6)
    except (InvalidOperation, ValueError):
        pass
    return 0


def snap_and_clamp_value(
    value: float,
    min_val: float | None,
    max_val: float | None,
    step: float | None,
) -> float | None:
    """Clamp value to [min_val, max_val] and snap to step without exceeding bounds."""
    val = parse_finite_float(value)
    if val is None:
        return None

    if min_val is not None:
        min_val = parse_finite_float(min_val)
        if min_val is None:
            return None
    if max_val is not None:
        max_val = parse_finite_float(max_val)
        if max_val is None:
            return None
    if min_val is not None and max_val is not None and min_val > max_val:
        return None

    if step is not None:
        parsed_step = parse_finite_float(step)
        if parsed_step is None or parsed_step <= 0.0:
            step = None
        else:
            step = parsed_step

    if min_val is not None and val < min_val:
        val = min_val
    if max_val is not None and val > max_val:
        val = max_val

    if step is not None and min_val is not None and max_val is not None:
        if step > (max_val - min_val):
            _LOGGER.warning(
                "FoxESS: ignoring bogus step=%s larger than range [%s, %s]",
                step,
                min_val,
                max_val,
            )
            step = None

    if step is not None:
        try:
            d_val = Decimal(str(val))
            d_step = Decimal(str(step))
            d_base = Decimal(str(min_val)) if min_val is not None else Decimal("0")
            steps = ((d_val - d_base) / d_step).to_integral_value(rounding=ROUND_HALF_UP)
            d_snapped = d_base + steps * d_step

            if max_val is not None:
                d_max = Decimal(str(max_val))
                if d_snapped > d_max:
                    candidate = d_snapped - d_step
                    d_min = Decimal(str(min_val)) if min_val is not None else None
                    if d_min is None or candidate >= d_min:
                        d_snapped = candidate
                    else:
                        d_snapped = d_max

            if min_val is not None:
                d_min = Decimal(str(min_val))
                if d_snapped < d_min:
                    candidate = d_snapped + d_step
                    d_max = Decimal(str(max_val)) if max_val is not None else None
                    if d_max is None or candidate <= d_max:
                        d_snapped = candidate
                    else:
                        d_snapped = d_min

            decimals = max(
                _step_decimals(step),
                _step_decimals(min_val) if min_val is not None else 0,
            )
            val = round(float(d_snapped), max(decimals, 0))
        except (InvalidOperation, ValueError, ArithmeticError) as err:
            _LOGGER.debug("FoxESS: Decimal snapping fallback for val=%s step=%s: %s", val, step, err)

    if min_val is not None and val < min_val:
        val = min_val
    if max_val is not None and val > max_val:
        val = max_val
    if val == 0.0:
        val = 0.0
    return val


def is_within_deadband(current: float, target: float, deadband_w: float, unit: str) -> bool:
    """Return True if |current - target| <= deadband_w (in entity's unit) using Decimal math."""
    curr = parse_finite_float(current)
    targ = parse_finite_float(target)
    db_w = parse_finite_float(deadband_w)
    if curr is None or targ is None or db_w is None:
        return False
    try:
        d_diff = abs(Decimal(str(curr)) - Decimal(str(targ)))
        d_db = Decimal(str(db_w)) / Decimal("1000") if unit == "kW" else Decimal(str(db_w))
        return d_diff <= d_db
    except (InvalidOperation, ValueError):
        return abs(curr - targ) <= watts_to_unit(db_w, unit)


def match_option(options: Any, candidates: tuple[str, ...]) -> str | None:
    """Find the highest-priority candidate present in options (case-insensitive).

    Iterates candidates in priority order so e.g. 'Force Charge' always wins over
    'Back-up' regardless of HA options list ordering. Never blindly falls back when
    options are missing or contain no match.
    """
    if not isinstance(options, (list, tuple)) or not options:
        return None
    norm_options: list[tuple[str, str]] = []
    for opt in options:
        if isinstance(opt, str):
            opt_norm = opt.strip().lower()
            if opt_norm:
                norm_options.append((opt_norm, opt))
    for cand in candidates:
        if not isinstance(cand, str):
            continue
        cand_norm = cand.strip().lower()
        if not cand_norm:
            continue
        for opt_norm, orig_opt in norm_options:
            if opt_norm == cand_norm:
                return orig_opt
    return None


class FoxessInverter(BaseInverter):
    """Driver for FoxESS Hybrid Inverters (H1, H3, H3 Smart, AIO, KH) via FoxESS Modbus.

    Supports native FoxESS work modes (Self Use, Feed-in First, Back-up, Force Charge,
    Force Discharge) and automatic W/kW unit scaling for `force_charge_power`,
    `force_discharge_power`, and `export_power_limit`.
    """

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_work_mode = config.get(CONF_FOXESS_SELECT_WORK_MODE)
        self._number_force_charge_power = config.get(CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER)
        self._number_force_discharge_power = config.get(CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER)
        self._number_export_power_limit = config.get(CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT)
        self._number_min_soc_on_grid = config.get(CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID)
        self._number_min_soc = config.get(CONF_FOXESS_NUMBER_MIN_SOC)
        self._number_max_charge_current = config.get(CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT)
        self._verified_export_limit_w: float | None = None

    def _plan_number_write(
        self,
        entity_id: str | None,
        power_w: float,
        deadband_w: float = FOXESS_POWER_DEADBAND_W,
        *,
        require_positive_target: bool = False,
    ) -> tuple[str, float | None, str | None]:
        """Validate and compute a planned number write.

        Returns (status, target_in_unit, unit) where status is one of:
          - 'unconfigured': entity_id not configured (caller may treat as no-op)
          - 'already_ok': current value is already within deadband of target
          - 'write': safe to write target_in_unit
          - 'failed': entity missing/unavailable/invalid unit/bounds/target
        """
        if not entity_id:
            return ("unconfigured", None, None)

        req_w = parse_finite_float(power_w)
        if req_w is None:
            _LOGGER.warning("FoxESS %s: ignoring invalid power value %r", entity_id, power_w)
            return ("failed", None, None)

        state = self.hass.states.get(entity_id)
        if state is None:
            return ("failed", None, None)
        if isinstance(state.state, str) and state.state.strip().lower() in _UNAVAILABLE_STATES:
            return ("failed", None, None)
        curr_val = parse_finite_float(state.state)
        if curr_val is None:
            _LOGGER.warning("FoxESS %s: non-finite/invalid current state %r", entity_id, state.state)
            return ("failed", None, None)

        attrs = state.attributes
        unit = detect_power_unit(attrs)
        if unit is None:
            _LOGGER.error(
                "FoxESS %s has unsupported unit_of_measurement=%r; refusing write",
                entity_id,
                attrs.get("unit_of_measurement") if isinstance(attrs, Mapping) else None,
            )
            return ("failed", None, None)

        min_val, max_val, step = get_number_bounds(attrs)
        if req_w == 0.0 and min_val is not None and min_val > 0.0:
            _LOGGER.warning(
                "FoxESS %s has positive min=%s %s; clamping zero request to min",
                entity_id,
                min_val,
                unit,
            )

        raw_target = watts_to_unit(req_w, unit)
        target = snap_and_clamp_value(raw_target, min_val, max_val, step)
        if target is None:
            _LOGGER.warning(
                "FoxESS %s: invalid bounds (min=%r, max=%r, step=%r); refusing write",
                entity_id,
                min_val,
                max_val,
                step,
            )
            return ("failed", None, None)

        if require_positive_target and target <= 0.0:
            _LOGGER.warning(
                "FoxESS %s: requested %.0f W snapped to <= 0 (%s %s); refusing forced mode",
                entity_id,
                req_w,
                target,
                unit,
            )
            return ("failed", None, None)

        if is_within_deadband(curr_val, target, deadband_w, unit):
            return ("already_ok", target, unit)

        return ("write", target, unit)

    async def _safe_select_option(
        self, entity_id: str | None, candidates: tuple[str, ...]
    ) -> bool:
        """Select the highest-priority matching option if not already active."""
        if not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        if state is None or not isinstance(state.state, str):
            return False
        current = state.state.strip().lower()
        if current in _UNAVAILABLE_STATES:
            return False

        attrs = state.attributes if isinstance(state.attributes, Mapping) else {}
        target_opt = match_option(attrs.get("options"), candidates)
        if not target_opt:
            _LOGGER.warning(
                "FoxESS %s has no matching option for candidates %s (available: %s)",
                entity_id,
                candidates,
                attrs.get("options"),
            )
            return False

        if current == target_opt.strip().lower():
            return False

        _LOGGER.info("Setting FoxESS %s option to %s", entity_id, target_opt)
        if not await self._call_inverter_service(
            "select",
            "select_option",
            {"entity_id": entity_id, "option": target_opt},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, target_opt)
        return True

    async def _safe_set_number(
        self,
        entity_id: str | None,
        power_w: float,
        deadband_w: float = FOXESS_POWER_DEADBAND_W,
    ) -> bool:
        """Set a power number entity (auto-scaled to W or kW) if changed beyond deadband."""
        status, target, unit = self._plan_number_write(entity_id, power_w, deadband_w)
        if status != "write" or target is None or unit is None or not entity_id:
            return False

        if unit == "kW":
            _LOGGER.info("Setting FoxESS %s value to %.3f kW", entity_id, target)
        else:
            _LOGGER.info("Setting FoxESS %s value to %.0f W", entity_id, target)

        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": target},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, target)
        return True

    async def _ensure_power_register(
        self,
        entity_id: str | None,
        power_w: float,
        deadband_w: float,
        *,
        require_positive_target: bool = False,
    ) -> bool:
        """Ensure a power register is confirmed at target (written or already within deadband).

        Returns True if unconfigured, already within deadband, or successfully written.
        Returns False if entity is unavailable/invalid or service write failed.
        """
        status, _, _ = self._plan_number_write(
            entity_id,
            power_w,
            deadband_w,
            require_positive_target=require_positive_target,
        )
        if status in ("unconfigured", "already_ok"):
            return True
        if status == "failed":
            return False
        return await self._safe_set_number(entity_id, power_w, deadband_w=deadband_w)

    async def async_hold_battery(self) -> None:
        """Hold battery in standby (prevent covering home load in cheap zone).

        Zeroes both forced charge and forced discharge power registers, then engages
        Back-up mode so FoxESS holds battery and supplies the house from grid.
        """
        _LOGGER.debug("FoxESS: Executing HOLD BATTERY (Standby)")
        fc_ok = await self._ensure_power_register(
            self._number_force_charge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        )
        fd_ok = await self._ensure_power_register(
            self._number_force_discharge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        )
        if not (fc_ok and fd_ok):
            _LOGGER.warning("FoxESS: Aborting HOLD mode switch; force power reset not confirmed")
            return
        await self._safe_select_option(self._select_work_mode, BACK_UP_OPTIONS)

    async def async_self_consumption(self) -> None:
        """Restore normal self-consumption (automatic home balancing from PV/Battery)."""
        _LOGGER.debug("FoxESS: Executing SELF CONSUMPTION")
        fc_ok = await self._ensure_power_register(
            self._number_force_charge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        )
        fd_ok = await self._ensure_power_register(
            self._number_force_discharge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        )
        if not (fc_ok and fd_ok):
            _LOGGER.warning("FoxESS: Aborting SELF USE mode switch; force power reset not confirmed")
            return
        await self._safe_select_option(self._select_work_mode, SELF_USE_OPTIONS)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit in Watts."""
        req_w = parse_finite_float(power_w)
        if req_w is None or req_w <= 0.0:
            _LOGGER.warning("FoxESS: Ignoring non-positive/invalid force charge power %r", power_w)
            return

        _LOGGER.debug("FoxESS: Executing FORCE CHARGE (%.0f W)", req_w)
        # 1. Zero opposing force discharge register
        if not await self._ensure_power_register(
            self._number_force_discharge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        ):
            _LOGGER.warning("FoxESS: Aborting FORCE CHARGE; force_discharge_power reset failed")
            return
        # 2. Set target force charge power BEFORE switching work mode
        if not await self._ensure_power_register(
            self._number_force_charge_power,
            req_w,
            FOXESS_POWER_DEADBAND_W,
            require_positive_target=True,
        ):
            _LOGGER.warning("FoxESS: Aborting FORCE CHARGE; force_charge_power write not confirmed")
            return
        # 3. Prefer Force Charge only when force_charge_power is configured; else Back-up
        mode_candidates = (
            FORCE_CHARGE_MODE_OPTIONS if self._number_force_charge_power else BACK_UP_OPTIONS
        )
        await self._safe_select_option(self._select_work_mode, mode_candidates)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge the battery to grid at the specified power limit in Watts (RCE Arbitrage)."""
        req_w = parse_finite_float(power_w)
        if req_w is None or req_w <= 0.0:
            _LOGGER.warning("FoxESS: Ignoring non-positive/invalid force export power %r", power_w)
            return

        _LOGGER.debug("FoxESS: Executing EXPORT TO GRID / ARBITRAGE (%.0f W)", req_w)
        # 1. Zero opposing force charge register
        if not await self._ensure_power_register(
            self._number_force_charge_power, 0.0, FOXESS_ZERO_DEADBAND_W
        ):
            _LOGGER.warning("FoxESS: Aborting EXPORT TO GRID; force_charge_power reset failed")
            return
        # 2. Set target force discharge power BEFORE switching work mode
        if not await self._ensure_power_register(
            self._number_force_discharge_power,
            req_w,
            FOXESS_POWER_DEADBAND_W,
            require_positive_target=True,
        ):
            _LOGGER.warning("FoxESS: Aborting EXPORT TO GRID; force_discharge_power write not confirmed")
            return
        # 3. Prefer Force Discharge only when force_discharge_power is configured; else Feed-in First
        mode_candidates = (
            FORCE_EXPORT_MODE_OPTIONS if self._number_force_discharge_power else FEED_IN_OPTIONS
        )
        await self._safe_select_option(self._select_work_mode, mode_candidates)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export power limit is at least min_limit (W), clamped to entity max."""
        if not self._number_export_power_limit:
            return
        req_w = parse_finite_float(min_limit)
        if req_w is None or req_w <= 0.0:
            return
        if self._verified_export_limit_w is not None and req_w <= self._verified_export_limit_w:
            return

        state = self.hass.states.get(self._number_export_power_limit)
        if state is None:
            return
        if isinstance(state.state, str) and state.state.strip().lower() in _UNAVAILABLE_STATES:
            return
        curr_val = parse_finite_float(state.state)
        if curr_val is None:
            return

        attrs = state.attributes
        unit = detect_power_unit(attrs)
        if unit is None:
            return
        min_val, max_val, step = get_number_bounds(attrs)
        target = snap_and_clamp_value(watts_to_unit(req_w, unit), min_val, max_val, step)
        if target is None or target <= 0.0:
            return

        try:
            d_curr = Decimal(str(curr_val))
            d_target = Decimal(str(target))
            d_tol = (
                Decimal(str(FOXESS_EXPORT_LIMIT_DEADBAND_W)) / Decimal("1000")
                if unit == "kW"
                else Decimal(str(FOXESS_EXPORT_LIMIT_DEADBAND_W))
            )
            already_high_enough = d_curr >= d_target - d_tol
        except (InvalidOperation, ValueError):
            already_high_enough = curr_val >= target - watts_to_unit(
                FOXESS_EXPORT_LIMIT_DEADBAND_W, unit
            )

        if already_high_enough:
            self._verified_export_limit_w = req_w
            return

        wrote = await self._safe_set_number(
            self._number_export_power_limit,
            req_w,
            deadband_w=FOXESS_EXPORT_LIMIT_DEADBAND_W,
        )
        if wrote:
            self._verified_export_limit_w = req_w

    def is_in_self_consumption(self) -> bool:
        """Return True if FoxESS is in Self Use with zeroed force charge/discharge limits."""
        if not self._select_work_mode:
            return False
        mode_state = self.hass.states.get(self._select_work_mode)
        if mode_state is None or not isinstance(mode_state.state, str):
            return False
        if mode_state.state.strip().lower() not in SELF_USE_OPTIONS:
            return False

        for ent_id in (self._number_force_charge_power, self._number_force_discharge_power):
            if not ent_id:
                continue
            st = self.hass.states.get(ent_id)
            if st is None:
                return False
            if isinstance(st.state, str) and st.state.strip().lower() in _UNAVAILABLE_STATES:
                return False
            val = parse_finite_float(st.state)
            if val is None:
                return False
            unit = detect_power_unit(st.attributes)
            if unit is None:
                return False
            min_val, _, _ = get_number_bounds(st.attributes)
            effective_zero = max(0.0, min_val) if min_val is not None else 0.0
            if not is_within_deadband(val, effective_zero, FOXESS_ZERO_DEADBAND_W, unit):
                return False

        return True

    async def async_apply_standby_prevention(self) -> None:
        """Heartbeat / Standby keepalive (handled internally by foxess_modbus)."""
        pass

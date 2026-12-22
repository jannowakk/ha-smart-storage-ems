"""Hoymiles HIT/HYT Hybrid Inverter Driver for Smart Storage EMS (ESPHome Modbus & Hoymiles Cloud)."""

import logging
import math
from typing import Any

from homeassistant.core import HomeAssistant

from ..const import (
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
    CONF_HOYMILES_RATED_POWER,
    CONF_HOYMILES_SELECT_EMS_MODE,
    DEFAULT_HOYMILES_RATED_POWER,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Canonical EMS Modes for Hoymiles HIT-G3 / HYT
HOYMILES_MODE_SELF_USE = "Autokonsumpcja (Self-Use)"
HOYMILES_MODE_GRID_CHARGE = "Ładowanie z sieci"
HOYMILES_MODE_GRID_DISCHARGE = "Rozładowanie do sieci"
HOYMILES_MODE_OFF_GRID = "Off-Grid"

# Ordered alias tuples for deterministic matching across Hoymiles Cloud, ESPHome Modbus & Polish/English labels
SELF_USE_OPTIONS: tuple[str, ...] = (
    "self-consumption mode",
    "self-consumption",
    "self consumption mode",
    "self consumption",
    "autokonsumpcja (self-use)",
    "self_use",
    "self-use",
    "self use",
    "autokonsumpcja",
    "general mode",
    "general",
)
GRID_CHARGE_OPTIONS: tuple[str, ...] = (
    "force charge mode",
    "force charge",
    "force_charge",
    "forced charge mode",
    "forced charge",
    "ładowanie z sieci",
    "grid_charge",
    "grid charge",
)
GRID_DISCHARGE_OPTIONS: tuple[str, ...] = (
    "force discharge mode",
    "force discharge",
    "force_discharge",
    "forced discharge mode",
    "forced discharge",
    "rozładowanie do sieci",
    "grid_discharge",
    "grid discharge",
)

_HOLD_RESERVE_SOC_TARGET = 100.0
_HOLD_RESERVE_SOC_ACTIVE_THRESHOLD = 99.0
_HOLD_REMEMBER_MAX_SOC = 95.0
_DEFAULT_RESTORE_SOC = 20.0
_DEFAULT_OFFGRID_RESTORE_SOC = 10.0


def _is_number(val: Any) -> bool:
    """Return True if val is a finite int/float (excluding bool, NaN, inf)."""
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


class HoymilesInverter(BaseInverter):
    """Driver for Hoymiles HIT/HYT Hybrid Inverters via Home Assistant entities (ESPHome Modbus / Hoymiles Cloud)."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_ems_mode = config.get(CONF_HOYMILES_SELECT_EMS_MODE)
        self._number_max_charge_power = config.get(CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER)
        self._number_max_discharge_power = config.get(CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER)
        self._number_force_charge_soc = config.get(CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC)
        self._number_force_discharge_soc = config.get(CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC)
        self._number_self_use_reserve_soc = config.get(CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC)
        self._last_discharge_power_pct: float | None = None
        self._last_self_use_reserve_soc: float | None = None
        try:
            rated = float(config.get(CONF_HOYMILES_RATED_POWER) or DEFAULT_HOYMILES_RATED_POWER)
            self._rated_power = rated if math.isfinite(rated) and rated > 0 else float(DEFAULT_HOYMILES_RATED_POWER)
        except (ValueError, TypeError):
            self._rated_power = float(DEFAULT_HOYMILES_RATED_POWER)

    def _get_state_attrs(self, entity_id: str) -> dict[str, Any]:
        """Return state attributes dict safely (guards against missing/mocked states)."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return {}
        attrs = getattr(state, "attributes", None)
        return attrs if isinstance(attrs, dict) else {}

    def _get_float_state(self, entity_id: str) -> float | None:
        """Parse finite numeric entity state safely, returning None if unavailable or invalid."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return None
        try:
            val = float(state.state)
            return val if math.isfinite(val) else None
        except (ValueError, TypeError):
            return None

    def _power_to_percent(self, power_w: int) -> float:
        """Convert power in Watts to percentage of rated inverter power (0.0% to 100.0%)."""
        if self._rated_power <= 0:
            return 100.0
        pct = round((power_w / self._rated_power) * 100.0, 1)
        return min(100.0, max(0.0, pct))

    def _power_for_entity(self, entity_id: str, power_w: int) -> float:
        """Convert requested power in Watts to the entity's native unit (%, W, or kW)."""
        safe_w = max(0.0, float(power_w))
        unit = str(self._get_state_attrs(entity_id).get("unit_of_measurement", "") or "").strip().lower()
        if unit in ("w", "watt", "watts"):
            return safe_w
        if unit in ("kw", "kilowatt", "kilowatts"):
            return round(safe_w / 1000.0, 2)
        return self._power_to_percent(int(safe_w))

    def _full_power_for_entity(self, entity_id: str) -> float:
        """Return full (unrestricted) power limit value in the entity's native unit."""
        attrs = self._get_state_attrs(entity_id)
        unit = str(attrs.get("unit_of_measurement", "") or "").strip().lower()
        if unit in ("w", "watt", "watts"):
            max_attr = attrs.get("max")
            if _is_number(max_attr) and float(max_attr) > 0:
                return float(max_attr)
            return self._rated_power if self._rated_power > 0 else float(DEFAULT_HOYMILES_RATED_POWER)
        if unit in ("kw", "kilowatt", "kilowatts"):
            max_attr = attrs.get("max")
            if _is_number(max_attr) and float(max_attr) > 0:
                return float(max_attr)
            return round((self._rated_power if self._rated_power > 0 else DEFAULT_HOYMILES_RATED_POWER) / 1000.0, 2)
        return 100.0

    def _normalize_number_value(self, entity_id: str, value: float) -> tuple[float, float]:
        """Clamp and quantize a target number value to entity min/max/step; return (normalized, tolerance)."""
        attrs = self._get_state_attrs(entity_id)
        min_val = attrs.get("min")
        max_val = attrs.get("max")
        step_val = attrs.get("step")

        target = float(value)
        if _is_number(min_val):
            target = max(float(min_val), target)
        if _is_number(max_val):
            target = min(float(max_val), target)

        tolerance = 0.5
        if _is_number(step_val) and float(step_val) > 0:
            step = float(step_val)
            # Align to entity min if available, else 0.0
            origin = float(min_val) if _is_number(min_val) else 0.0
            steps = round((target - origin) / step)
            target = origin + steps * step
            if step >= 1.0:
                target = float(round(target))
            else:
                target = round(target, 4)
            # Re-clamp after rounding in case of floating-point edge
            if _is_number(min_val):
                target = max(float(min_val), target)
            if _is_number(max_val):
                target = min(float(max_val), target)
            tolerance = min(0.5, step / 2.0)

        return target, tolerance

    def _find_matching_option(
        self, entity_id: str, candidates: tuple[str, ...] | list[str]
    ) -> str | None:
        """Find the matching option string from the entity's available options attribute."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return None
        attrs = self._get_state_attrs(entity_id)
        options = attrs.get("options")
        candidates_lower = {c.strip().lower() for c in candidates}

        if isinstance(options, (list, tuple)) and len(options) > 0:
            for opt in options:
                if isinstance(opt, str) and opt.strip().lower() in candidates_lower:
                    return opt
            _LOGGER.warning(
                "Hoymiles %s: none of %s matched available options %s",
                entity_id,
                list(candidates),
                list(options),
            )
            return None

        # Deterministic fallback only when options attribute is unavailable/empty
        return candidates[0] if candidates else None

    async def _safe_select_option(
        self, entity_id: str, candidates: tuple[str, ...] | list[str]
    ) -> None:
        """Select an option matching one of the candidate strings."""
        state = self.hass.states.get(entity_id)
        current = str(state.state).strip().lower() if state and state.state is not None else ""
        candidates_lower = {c.strip().lower() for c in candidates}
        if current in candidates_lower:
            return

        target_opt = self._find_matching_option(entity_id, candidates)
        if not target_opt:
            return

        _LOGGER.info("Setting Hoymiles %s option to %s", entity_id, target_opt)
        if not await self._call_inverter_service(
            "select",
            "select_option",
            {"entity_id": entity_id, "option": target_opt},
            blocking=True,
        ):
            return
        self._record_write(entity_id, target_opt)

    async def _safe_set_number(self, entity_id: str, value: float) -> None:
        """Set a number entity value if changed beyond tolerance, respecting min/max/step."""
        target, tolerance = self._normalize_number_value(entity_id, value)
        curr_val = self._get_float_state(entity_id)
        if curr_val is not None and abs(curr_val - target) < tolerance:
            return

        _LOGGER.info("Setting Hoymiles %s value to %s", entity_id, target)
        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": target},
            blocking=True,
        ):
            return
        self._record_write(entity_id, target)

    def _resolve_self_use_restore_soc(self, fallback: float = _DEFAULT_RESTORE_SOC) -> float:
        """Determine target Self-Consumption Reserve SoC when leaving HOLD or on off-grid."""
        if self.dynamic_min_soc_pct is not None:
            raw = float(self.dynamic_min_soc_pct)
        elif self._last_self_use_reserve_soc is not None:
            raw = self._last_self_use_reserve_soc
        else:
            raw = fallback
        return max(0.0, min(_HOLD_REMEMBER_MAX_SOC, raw))

    def is_in_self_consumption(self) -> bool:
        """Return True if inverter is confirmed in active self-consumption (and NOT in HOLD)."""
        if not self._select_ems_mode:
            return False
        state = self.hass.states.get(self._select_ems_mode)
        if state is None or state.state is None:
            return False
        if str(state.state).strip().lower() not in SELF_USE_OPTIONS:
            return False

        if self._number_self_use_reserve_soc:
            reserve_soc = self._get_float_state(self._number_self_use_reserve_soc)
            if reserve_soc is None:
                return False
            hold_target, _ = self._normalize_number_value(
                self._number_self_use_reserve_soc, _HOLD_RESERVE_SOC_TARGET
            )
            if reserve_soc >= max(hold_target - 1.0, 0.0):
                return False
        elif self._number_max_discharge_power:
            disch_val = self._get_float_state(self._number_max_discharge_power)
            if disch_val is None or disch_val <= 1.0:
                return False

        return True

    async def async_hold_battery(self) -> None:
        """Hold battery in standby (prevent discharge without grid charging).

        Strategy A (Reserve-SoC HOLD, e.g. Hoymiles Cloud): raise Self-Consumption Reserve SoC
        to 100% and switch to Self-Consumption Mode. Keeps EPS/blackout safe and avoids touching
        Force Charge/Discharge power sliders.
        Strategy B (Power-Limit HOLD, e.g. local ESPHome Modbus): zero charge/discharge power
        limits and switch to Self-Use.
        """
        if self._number_self_use_reserve_soc:
            cur_soc = self._get_float_state(self._number_self_use_reserve_soc)
            if cur_soc is not None and cur_soc < _HOLD_REMEMBER_MAX_SOC:
                self._last_self_use_reserve_soc = cur_soc
            await self._safe_set_number(
                self._number_self_use_reserve_soc, _HOLD_RESERVE_SOC_TARGET
            )
            if self._select_ems_mode:
                await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)
            return

        if self._number_max_discharge_power:
            cur = self._get_float_state(self._number_max_discharge_power)
            if cur is not None and cur > 0.0:
                self._last_discharge_power_pct = cur
            await self._safe_set_number(self._number_max_discharge_power, 0.0)
        if self._number_max_charge_power:
            await self._safe_set_number(self._number_max_charge_power, 0.0)
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)

    async def async_self_consumption(self) -> None:
        """Restore standard self-consumption mode."""
        if self._number_self_use_reserve_soc:
            restore_soc = self._resolve_self_use_restore_soc(_DEFAULT_RESTORE_SOC)
            await self._safe_set_number(self._number_self_use_reserve_soc, restore_soc)
            if self._select_ems_mode:
                await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)
            return

        if self._number_max_charge_power:
            await self._safe_set_number(
                self._number_max_charge_power,
                self._full_power_for_entity(self._number_max_charge_power),
            )
        if self._number_max_discharge_power:
            await self._safe_set_number(
                self._number_max_discharge_power,
                self._last_discharge_power_pct
                or self._full_power_for_entity(self._number_max_discharge_power),
            )
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit."""
        # Set target SoC and power limit BEFORE switching mode to avoid power spikes
        if self._number_force_charge_soc:
            await self._safe_set_number(self._number_force_charge_soc, 100.0)
        if self._number_max_charge_power:
            target_power = self._power_for_entity(self._number_max_charge_power, power_w)
            await self._safe_set_number(self._number_max_charge_power, target_power)
        if not self._number_self_use_reserve_soc and self._number_max_discharge_power:
            # Restore discharge limit only if frozen at 0 by Power-Limit HOLD (keep user limits)
            cur_disch = self._get_float_state(self._number_max_discharge_power)
            if cur_disch is not None and cur_disch <= 1.0:
                await self._safe_set_number(
                    self._number_max_discharge_power,
                    self._last_discharge_power_pct
                    or self._full_power_for_entity(self._number_max_discharge_power),
                )
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, GRID_CHARGE_OPTIONS)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge battery to grid at specified power limit."""
        if self._number_force_discharge_soc:
            base_cutoff = (
                _DEFAULT_RESTORE_SOC
                if self.dynamic_min_soc_pct is None
                else float(self.dynamic_min_soc_pct)
            )
            cutoff_soc = max(10.0, min(90.0, base_cutoff))
            await self._safe_set_number(self._number_force_discharge_soc, cutoff_soc)
        if self._number_max_discharge_power:
            target_power = self._power_for_entity(self._number_max_discharge_power, power_w)
            await self._safe_set_number(self._number_max_discharge_power, target_power)
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, GRID_DISCHARGE_OPTIONS)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export is allowed."""
        pass

    async def async_on_offgrid(self) -> None:
        """Emergency failsafe on blackout: immediately restore full discharge capability for EPS."""
        _LOGGER.warning(
            "Hoymiles: Grid outage detected! Restoring discharge capability for EPS."
        )
        # Each step is attempted independently so one failure cannot block unlocking.
        if self._number_self_use_reserve_soc:
            try:
                restore_soc = self._resolve_self_use_restore_soc(_DEFAULT_OFFGRID_RESTORE_SOC)
                await self._safe_set_number(self._number_self_use_reserve_soc, restore_soc)
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Hoymiles off-grid: failed to restore reserve SoC: %s", err)
        if self._number_max_discharge_power:
            cur_disch = self._get_float_state(self._number_max_discharge_power)
            should_restore_power = (
                not self._number_self_use_reserve_soc
                or (cur_disch is not None and cur_disch <= 1.0)
            )
            if should_restore_power:
                try:
                    await self._safe_set_number(
                        self._number_max_discharge_power,
                        self._last_discharge_power_pct
                        or self._full_power_for_entity(self._number_max_discharge_power),
                    )
                except Exception as err:  # noqa: BLE001
                    _LOGGER.error(
                        "Hoymiles off-grid: failed to restore discharge limit: %s", err
                    )
        if self._select_ems_mode:
            try:
                await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Hoymiles off-grid: failed to select self-use: %s", err)

    async def async_apply_standby_prevention(self) -> None:
        """Keep battery alive in standby if needed."""
        pass

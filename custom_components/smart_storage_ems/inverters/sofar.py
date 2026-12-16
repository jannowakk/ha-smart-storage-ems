"""Sofar Solar HYD (HYD 3K-6K-ES, HYD 3K-6K-EP, HYD 5K-20K-3PH) Hybrid Inverter Driver."""

import asyncio
import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_SOFAR_BUTTON_COMMIT,
    CONF_SOFAR_NUMBER_CHARGE_POWER,
    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
    CONF_SOFAR_SELECT_WORK_MODE,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Canonical Sofar HYD Work Modes
SOFAR_MODE_SELF_USE = "Self-use"
SOFAR_MODE_PASSIVE = "Passive Mode"
SOFAR_MODE_TIME_OF_USE = "Time-of-use"
SOFAR_MODE_TIMING = "Timing Mode"

SELF_USE_OPTIONS = ("Self Use", "Self-use", "self_use", "autoconsumption", "autokonsumpcja")
PASSIVE_OPTIONS = ("Passive Mode", "Passive", "passive_mode", "tryb pasywny")


class SofarInverter(BaseInverter):
    """Driver for Sofar Solar HYD Hybrid Inverters via high-level Home Assistant entities.

    Sofar HYD supports direct power control in Watts via passive mode or self-use mode.
    Hardware failsafe: If HA communication ceases, Sofar automatically reverts to Self-Use.
    """

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_work_mode = config.get(CONF_SOFAR_SELECT_WORK_MODE)
        self._number_charge_power = config.get(CONF_SOFAR_NUMBER_CHARGE_POWER)
        self._number_discharge_power = config.get(CONF_SOFAR_NUMBER_DISCHARGE_POWER)
        self._button_commit = config.get(CONF_SOFAR_BUTTON_COMMIT)
        self._timeout_button_warned: bool = False

    def _find_matching_option(self, entity_id: str, candidates: tuple[str, ...] | list[str] | set[str]) -> str | None:
        """Find the matching option string from entity's available options attribute."""
        state = self.hass.states.get(entity_id)
        if not state:
            return None
        options = state.attributes.get("options", [])
        candidates_lower = [c.lower() for c in candidates]
        for opt in options:
            if opt.lower() in candidates_lower:
                return opt
        # Fallback deterministyczny - zwraca pierwszy zdefiniowany kandydat w ustalonej kolejności
        for c in candidates:
            return c
        return None

    async def _safe_select_option(self, entity_id: str, candidates: tuple[str, ...] | list[str] | set[str]) -> bool:
        """Select an option matching one of the candidate strings. Returns True if written."""
        state = self.hass.states.get(entity_id)
        current = state.state.lower() if state else ""
        if current in {c.lower() for c in candidates}:
            return False

        target_opt = self._find_matching_option(entity_id, candidates)
        if not target_opt:
            return False

        _LOGGER.info("Setting Sofar %s option to %s", entity_id, target_opt)
        if not await self._call_inverter_service(
            "select",
            "select_option",
            {"entity_id": entity_id, "option": target_opt},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, target_opt)
        return True

    def _get_number_bounds(self, entity_id: str) -> tuple[float | None, float | None]:
        """Return (min, max) numeric bounds from HA entity attributes if available."""
        state = self.hass.states.get(entity_id)
        if not state:
            return (None, None)
        attrs = getattr(state, "attributes", None)
        if not isinstance(attrs, dict):
            return (None, None)
        min_val = attrs.get("min")
        max_val = attrs.get("max")
        parsed_min: float | None = None
        parsed_max: float | None = None
        try:
            if min_val is not None:
                parsed_min = float(min_val)
        except (ValueError, TypeError):
            parsed_min = None
        try:
            if max_val is not None:
                parsed_max = float(max_val)
        except (ValueError, TypeError):
            parsed_max = None
        return (parsed_min, parsed_max)

    def _uses_negative_discharge(self, entity_id: str) -> bool:
        """Return True if discharge power entity uses negative values (e.g. Sofar G3 passive_minimum_battery_power)."""
        min_val, _ = self._get_number_bounds(entity_id)
        return min_val is not None and min_val < 0.0

    def _is_bidirectional_window_mode(self) -> bool:
        """Return True for Sofar G3 solax_modbus [min, max] battery power window entities.

        In Sofar G3 Passive Mode, passive_minimum_battery_power has range [-P, +P].
        To force grid charging at +P, both min and max must be set to +P (setting min=0, max=+P
        only allows PV surplus charging up to +P and does not draw from the grid).
        """
        if not self._number_charge_power or not self._number_discharge_power:
            return False
        min_val, max_val = self._get_number_bounds(self._number_discharge_power)
        return min_val is not None and max_val is not None and min_val < 0.0 and max_val > 0.0

    async def _safe_set_number(self, entity_id: str, value: float) -> bool:
        """Set a number entity value if changed beyond deadband, clamped to entity bounds. Returns True if written."""
        min_bound, max_bound = self._get_number_bounds(entity_id)
        if min_bound is not None and value < min_bound:
            value = min_bound
        if max_bound is not None and value > max_bound:
            value = max_bound
        if value == 0.0:
            value = 0.0

        state = self.hass.states.get(entity_id)
        if state:
            try:
                curr_val = float(state.state)
                # Deadband 50 W to avoid continuous flash wear
                if abs(curr_val - value) < 50.0:
                    return False
            except (ValueError, TypeError):
                pass

        _LOGGER.info("Setting Sofar %s value to %.0f W", entity_id, value)
        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": value},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, value)
        return True

    async def _safe_press_commit(self) -> None:
        """Press optional commit button (required by solax_modbus Sofar passive mode).

        Refuses to press ``*timeout*`` configuration buttons (e.g. ``passive_update_timeout``),
        which write persistent timeout settings to EEPROM rather than committing power setpoints.
        Every physical press is always recorded in the EEPROM/write counter.
        """
        if not self._button_commit:
            return
        if "timeout" in self._button_commit.lower():
            if not self._timeout_button_warned:
                _LOGGER.error(
                    "Sofar EEPROM guard: refusing to press '%s' because '*timeout*' buttons "
                    "write persistent timeout config to EEPROM. Configure "
                    "'button.*_passive_update_battery_charge_discharge' instead.",
                    self._button_commit,
                )
                self._timeout_button_warned = True
            return
        _LOGGER.info("Pressing Sofar commit button %s", self._button_commit)
        if not await self._call_inverter_service(
            "button",
            "press",
            {"entity_id": self._button_commit},
            blocking=True,
        ):
            return
        self._record_write(self._button_commit, "press")

    async def _zero_power_limits(self) -> bool:
        """Zero both charge/discharge power limits in min<=max safe order. Returns True if any written."""
        changed = False
        # Determine whether current min_power is positive (coming from Charge) to keep min <= max
        min_is_positive = False
        if self._number_discharge_power:
            st = self.hass.states.get(self._number_discharge_power)
            try:
                if st and float(st.state) > 0.0:
                    min_is_positive = True
            except (ValueError, TypeError):
                pass

        if min_is_positive:
            if self._number_discharge_power:
                changed |= await self._safe_set_number(self._number_discharge_power, 0.0)
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, 0.0)
        else:
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, 0.0)
            if self._number_discharge_power:
                changed |= await self._safe_set_number(self._number_discharge_power, 0.0)
        return changed

    async def async_hold_battery(self) -> None:
        """Hold battery in standby (0 W discharge, prevent covering home load in cheap zone)."""
        changed = False
        if self._select_work_mode:
            changed |= await self._safe_select_option(self._select_work_mode, PASSIVE_OPTIONS)
        changed |= await self._zero_power_limits()
        if changed:
            await self._safe_press_commit()

    async def async_self_consumption(self) -> None:
        """Restore normal self-consumption (automatic home balancing)."""
        await self._zero_power_limits()
        if self._select_work_mode:
            await self._safe_select_option(self._select_work_mode, SELF_USE_OPTIONS)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit in Watts."""
        changed = False
        target_w = abs(float(power_w))
        if self._select_work_mode:
            changed |= await self._safe_select_option(self._select_work_mode, PASSIVE_OPTIONS)
        if self._is_bidirectional_window_mode():
            # Sofar G3 Passive Mode [min, max]: raise max first, then min = +power_w to force grid charge
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, target_w)
            if self._number_discharge_power:
                changed |= await self._safe_set_number(self._number_discharge_power, target_w)
        else:
            if self._number_discharge_power:
                changed |= await self._safe_set_number(self._number_discharge_power, 0.0)
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, target_w)
        if changed:
            await self._safe_press_commit()

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge the battery to grid at the specified power limit in Watts."""
        changed = False
        target_w = abs(float(power_w))
        if self._select_work_mode:
            changed |= await self._safe_select_option(self._select_work_mode, PASSIVE_OPTIONS)
        if self._is_bidirectional_window_mode():
            # Sofar G3 Passive Mode [min, max]: lower min first, then max = -power_w to force discharge
            if self._number_discharge_power:
                changed |= await self._safe_set_number(self._number_discharge_power, -target_w)
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, -target_w)
        else:
            if self._number_charge_power:
                changed |= await self._safe_set_number(self._number_charge_power, 0.0)
            if self._number_discharge_power:
                disch_w = -target_w if self._uses_negative_discharge(self._number_discharge_power) else target_w
                changed |= await self._safe_set_number(self._number_discharge_power, disch_w)
        if changed:
            await self._safe_press_commit()

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export is permitted."""
        pass

    async def async_apply_standby_prevention(self) -> None:
        """No-op: never press Sofar commit buttons in a periodic loop (protects EEPROM)."""
        pass

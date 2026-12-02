"""Deye / SunSynk / Sol-Ark Hybrid Inverter Driver for Smart Storage EMS."""

import asyncio
import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
    CONF_DEYE_NUMBER_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
    CONF_DEYE_SELECT_WORK_MODE,
    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
    CONF_DEYE_SWITCH_GRID_CHARGE,
    CONF_DEYE_SWITCH_SELL_SOLAR,
    DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_DEYE_MAX_CURRENT,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)


class DeyeInverter(BaseInverter):
    """Driver for Deye / SunSynk Hybrid Inverters via high-level Home Assistant entities."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_work_mode = config.get(CONF_DEYE_SELECT_WORK_MODE)
        self._switch_grid_charge = config.get(CONF_DEYE_SWITCH_GRID_CHARGE)
        self._switch_sell_solar = config.get(CONF_DEYE_SWITCH_SELL_SOLAR)
        self._number_charge_current = config.get(CONF_DEYE_NUMBER_CHARGE_CURRENT)
        self._number_discharge_current = config.get(CONF_DEYE_NUMBER_DISCHARGE_CURRENT)
        self._sensor_battery_voltage = config.get(CONF_DEYE_SENSOR_BATTERY_VOLTAGE)
        self._nominal_voltage = float(
            config.get(CONF_DEYE_BATTERY_NOMINAL_VOLTAGE) or DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE
        )
        self._last_discharge_current_cap: float | None = None
        self._last_self_consumption_mode: str | None = None

    def _get_entity_max_current(self, entity_id: str | None) -> float:
        """Read hardware max current (A) from HA number entity attributes, falling back safely."""
        if entity_id:
            state = self.hass.states.get(entity_id)
            if state and hasattr(state, "attributes") and isinstance(state.attributes, dict):
                raw_max = state.attributes.get("max")
                if raw_max is not None:
                    try:
                        max_val = float(raw_max)
                        if 5.0 <= max_val <= 1000.0:
                            return max_val
                    except (ValueError, TypeError):
                        pass
        if self._last_discharge_current_cap is not None and self._last_discharge_current_cap > 5.0:
            return self._last_discharge_current_cap
        return DEFAULT_DEYE_MAX_CURRENT

    def _get_battery_voltage(self) -> float:
        """Get live battery voltage from sensor or fallback to configured nominal voltage."""
        if self._sensor_battery_voltage:
            state = self.hass.states.get(self._sensor_battery_voltage)
            if state:
                try:
                    val = float(state.state)
                    if 40.0 <= val <= 800.0:
                        return val
                except (ValueError, TypeError):
                    pass
        return self._nominal_voltage

    def _power_to_amperes(
        self,
        power_w: int,
        max_current: float | None = None,
        entity_id: str | None = None,
    ) -> float:
        """Convert target power in Watts to target current in Amperes."""
        voltage = self._get_battery_voltage()
        if voltage <= 0:
            voltage = self._nominal_voltage
        effective_max = (
            float(max_current)
            if max_current is not None
            else self._get_entity_max_current(entity_id)
        )
        current = round(power_w / voltage, 1)
        return min(effective_max, max(0.0, current))

    async def _async_set_select(self, entity_id: str | None, options_preference: list[str]) -> bool:
        """Set a select entity to the first matching valid option supported by the inverter."""
        if not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        if not state:
            _LOGGER.warning("Deye: Entity %s not found in Home Assistant", entity_id)
            return False

        available_options = state.attributes.get("options", [])
        target_option = None
        for opt in options_preference:
            if opt in available_options:
                target_option = opt
                break

        if not target_option:
            # Fallback: if options attribute is empty, try the primary preferred option directly
            target_option = options_preference[0]

        if state.state == target_option:
            _LOGGER.debug("Deye: Entity %s already in option %s", entity_id, target_option)
            return False

        # Send command with readback verification and retry (essential for lossy Wi-Fi dongles / Solarman)
        for attempt in range(1, 3):
            _LOGGER.info("Deye: Setting %s -> %s (attempt %d/2)", entity_id, target_option, attempt)
            await self.hass.services.async_call(
                "select",
                "select_option",
                {"entity_id": entity_id, "option": target_option},
                blocking=True,
            )
            self._record_write(entity_id, target_option)

            # Wait and verify readback from inverter
            await asyncio.sleep(2.0)
            verify_state = self.hass.states.get(entity_id)
            if verify_state and verify_state.state == target_option:
                _LOGGER.debug("Deye: %s confirmed -> %s", entity_id, target_option)
                return True
            _LOGGER.warning(
                "Deye: Readback verification pending/mismatch for %s (got %s, expected %s). Retrying...",
                entity_id,
                verify_state.state if verify_state else "None",
                target_option,
            )

        return True

    async def _async_set_switch(self, entity_id: str | None, turn_on: bool) -> bool:
        """Helper to safely turn a switch on or off with readback verification."""
        if not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        if not state:
            return False

        target_state = "on" if turn_on else "off"
        if state.state == target_state:
            _LOGGER.debug("Deye: Switch %s already %s", entity_id, target_state)
            return False

        service = "turn_on" if turn_on else "turn_off"
        for attempt in range(1, 3):
            _LOGGER.info("Deye: Calling switch.%s for %s (attempt %d/2)", service, entity_id, attempt)
            await self.hass.services.async_call("switch", service, {"entity_id": entity_id}, blocking=True)
            self._record_write(entity_id, target_state)

            await asyncio.sleep(2.0)
            verify_state = self.hass.states.get(entity_id)
            if verify_state and verify_state.state == target_state:
                _LOGGER.debug("Deye: Switch %s confirmed -> %s", entity_id, target_state)
                return True
            _LOGGER.warning(
                "Deye: Switch readback mismatch for %s (got %s, expected %s). Retrying...",
                entity_id,
                verify_state.state if verify_state else "None",
                target_state,
            )

        return True

    async def _async_set_number(
        self, entity_id: str | None, value: float, deadband: float = 2.0, force: bool = False
    ) -> bool:
        """Helper to set a number entity with deadband in Amperes and readback verification."""
        if not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        if not state:
            return False

        if not force:
            try:
                current_val = float(state.state)
                if abs(current_val - value) < deadband:
                    _LOGGER.debug(
                        "Deye: Entity %s current value %.1fA within deadband (%.1fA) of %.1fA. Skipping.",
                        entity_id,
                        current_val,
                        deadband,
                        value,
                    )
                    return False
            except (ValueError, TypeError):
                pass

        for attempt in range(1, 3):
            _LOGGER.info("Deye: Setting %s -> %.1f A (attempt %d/2)", entity_id, value, attempt)
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": entity_id, "value": value},
                blocking=True,
            )
            self._record_write(entity_id, value)

            await asyncio.sleep(2.0)
            verify_state = self.hass.states.get(entity_id)
            if verify_state:
                try:
                    curr_val = float(verify_state.state)
                    if abs(curr_val - value) <= max(1.0, deadband):
                        _LOGGER.debug("Deye: Number %s confirmed -> %.1f A", entity_id, curr_val)
                        return True
                except (ValueError, TypeError):
                    pass
            _LOGGER.warning(
                "Deye: Number readback mismatch for %s (got %s, expected %.1f A). Retrying...",
                entity_id,
                verify_state.state if verify_state else "None",
                value,
            )

        return True

    async def async_hold_battery(self) -> None:
        """Put battery into standby (freeze discharge: discharge current = 0A)."""
        _LOGGER.debug("Deye: Executing HOLD BATTERY (Max Discharge Current = 0A)")
        # Remember previous normal discharge current before freezing
        if self._number_discharge_current:
            state = self.hass.states.get(self._number_discharge_current)
            if state:
                try:
                    val = float(state.state)
                    if val > 5.0:
                        self._last_discharge_current_cap = val
                except (ValueError, TypeError):
                    pass

        await self._async_set_number(self._number_discharge_current, 0.0, deadband=0.5, force=True)
        # Disable forced grid charging switch if active
        await self._async_set_switch(self._switch_grid_charge, False)

    async def async_self_consumption(self) -> None:
        """Put inverter into normal self-consumption (preserve user's discharge cap and Zero Export mode)."""
        _LOGGER.debug("Deye: Executing SELF CONSUMPTION")
        # 1. Preserve user's existing discharge current cap (>5A), or restore it if currently frozen (<=5A)
        if self._number_discharge_current:
            cur_state = self.hass.states.get(self._number_discharge_current)
            cur_val: float | None = None
            if cur_state:
                try:
                    cur_val = float(cur_state.state)
                except (ValueError, TypeError):
                    cur_val = None

            if cur_val is not None and cur_val > 5.0:
                # Inverter is already un-frozen with user's configured discharge limit (e.g. 185A / 350A) -> preserve!
                self._last_discharge_current_cap = cur_val
                _LOGGER.debug(
                    "Deye: Discharge current already active (%.1f A). Preserving user limit.",
                    cur_val,
                )
            else:
                restore_current = (
                    self._last_discharge_current_cap
                    if (self._last_discharge_current_cap is not None and self._last_discharge_current_cap > 5.0)
                    else self._get_entity_max_current(self._number_discharge_current)
                )
                await self._async_set_number(self._number_discharge_current, restore_current, deadband=2.0)
        # 2. Ensure grid charging switch is off during standard self-consumption
        await self._async_set_switch(self._switch_grid_charge, False)
        # 3. Preserve user's Zero Export mode (Zero Export To Load vs Zero Export To CT)
        if self._select_work_mode:
            current_state = self.hass.states.get(self._select_work_mode)
            curr_val = current_state.state if current_state else ""
            self_modes = {
                "Zero Export To Load",
                "Zero Export to Load",
                "Zero Export To CT",
                "Zero Export to CT",
                "Zero Export",
                "Load First",
            }
            if curr_val in self_modes:
                # Inverter is already in a valid self-consumption mode - keep it intact!
                self._last_self_consumption_mode = curr_val
                _LOGGER.debug("Deye: Work mode already in self-consumption (%s). Preserving.", curr_val)
            else:
                # We were exporting; restore previous self-consumption mode or fallback to safe options
                target_opts: list[str] = []
                if self._last_self_consumption_mode:
                    target_opts.append(self._last_self_consumption_mode)
                target_opts.extend(
                    ["Zero Export To Load", "Zero Export To CT", "Zero Export to CT", "Zero Export", "Load First"]
                )
                await self._async_set_select(self._select_work_mode, target_opts)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge battery from grid/PV at calculated target current in Amperes."""
        target_amperes = self._power_to_amperes(power_w, entity_id=self._number_charge_current)
        _LOGGER.info("Deye: Executing FORCE CHARGE (%d W -> %.1f A)", power_w, target_amperes)

        # 1. Enable Grid Charge switch
        await self._async_set_switch(self._switch_grid_charge, True)
        # 2. Set charge current
        await self._async_set_number(self._number_charge_current, target_amperes, deadband=2.0)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge battery to grid (arbitrage / export)."""
        target_amperes = self._power_to_amperes(power_w, entity_id=self._number_discharge_current)
        _LOGGER.info("Deye: Executing EXPORT TO GRID (%d W -> %.1f A)", power_w, target_amperes)

        # 1. Allow Export mode in work mode (Export First for Deye/Solarman)
        await self._async_set_select(
            self._select_work_mode,
            ["Export First", "Selling", "Solar Sell", "Allow Export"],
        )
        # 2. Ensure Sell Solar switch is enabled if present
        await self._async_set_switch(self._switch_sell_solar, True)
        # 3. Set discharge current limit to match target export power
        await self._async_set_number(self._number_discharge_current, target_amperes, deadband=2.0)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure export is allowed (sell solar active)."""
        if self._switch_sell_solar:
            await self._async_set_switch(self._switch_sell_solar, True)

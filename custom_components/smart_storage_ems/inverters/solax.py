"""SolaX Hybrid Inverter Driver (X1/X3 Hybrid Gen3/Gen4) via SolaX Modbus."""

import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE,
    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
    CONF_SOLAX_SELECT_MANUAL_MODE,
    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
    DEFAULT_SOLAX_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_SOLAX_MAX_CURRENT,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Canonical SolaX Charger Use Modes in wills106/homeassistant-solax-modbus
SELF_USE_OPTIONS = {"self use mode", "self use", "self_use", "self-use"}
FEED_IN_OPTIONS = {"feedin priority", "feed in priority", "feed-in priority", "feed_in_priority", "feedin_priority"}
BACK_UP_OPTIONS = {"back up mode", "back up", "backup mode", "backup", "back_up_mode"}
MANUAL_OPTIONS = {"manual mode", "manual", "manual_mode"}

# Canonical Manual Submodes in SolaX Modbus
FORCE_CHARGE_OPTIONS = {"force charge", "force_charge", "charge"}
FORCE_DISCHARGE_OPTIONS = {"force discharge", "force_discharge", "discharge"}
STOP_OPTIONS = {"stop", "self use", "self use mode", "normal"}


class SolaxInverter(BaseInverter):
    """Driver for SolaX Hybrid Inverters (X1/X3 Hybrid Gen3 & Gen4) via SolaX Modbus integration.

    Supports native SolaX charger modes (Self Use, Back Up, Feedin Priority, Manual)
    and charge/discharge current regulation in Amperes.
    """

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_charger_use_mode = config.get(CONF_SOLAX_SELECT_CHARGER_USE_MODE)
        self._select_manual_mode = config.get(CONF_SOLAX_SELECT_MANUAL_MODE)
        self._number_charge_current = config.get(CONF_SOLAX_NUMBER_CHARGE_CURRENT)
        self._number_discharge_current = config.get(CONF_SOLAX_NUMBER_DISCHARGE_CURRENT)
        self._sensor_battery_voltage = config.get(CONF_SOLAX_SENSOR_BATTERY_VOLTAGE)
        self._nominal_voltage = float(
            config.get(CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE, DEFAULT_SOLAX_BATTERY_NOMINAL_VOLTAGE)
        )
        self._max_current = DEFAULT_SOLAX_MAX_CURRENT

    def _get_battery_voltage(self) -> float:
        """Get live battery voltage from sensor or fallback to nominal voltage."""
        if self._sensor_battery_voltage:
            state = self.hass.states.get(self._sensor_battery_voltage)
            if state:
                try:
                    val = float(state.state)
                    if 50.0 <= val <= 800.0:
                        return val
                except (ValueError, TypeError):
                    pass
        return self._nominal_voltage

    def _power_to_amperes(self, power_w: int) -> float:
        """Convert target power in Watts to target current in Amperes."""
        voltage = self._get_battery_voltage()
        if voltage <= 0:
            voltage = self._nominal_voltage
        current = round(power_w / voltage, 1)
        return min(self._max_current, max(0.0, current))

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

    async def _safe_select_option(self, entity_id: str | None, candidates: tuple[str, ...] | list[str] | set[str]) -> None:
        """Select an option matching one of the candidate strings."""
        if not entity_id:
            return
        state = self.hass.states.get(entity_id)
        current = state.state.lower() if state else ""
        if current in candidates:
            return

        target_opt = self._find_matching_option(entity_id, candidates)
        if not target_opt:
            return

        _LOGGER.info("Setting SolaX %s option to %s", entity_id, target_opt)
        if not await self._call_inverter_service(
            "select",
            "select_option",
            {"entity_id": entity_id, "option": target_opt},
            blocking=True,
        ):
            return
        self._record_write(entity_id, target_opt)

    async def _safe_set_number(self, entity_id: str | None, value: float, deadband: float = 0.5) -> None:
        """Set a number entity value if changed beyond deadband."""
        if not entity_id:
            return
        state = self.hass.states.get(entity_id)
        if state:
            try:
                curr_val = float(state.state)
                if abs(curr_val - value) < deadband:
                    return
            except (ValueError, TypeError):
                pass

        _LOGGER.info("Setting SolaX %s value to %.1f A", entity_id, value)
        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": value},
            blocking=True,
        ):
            return
        self._record_write(entity_id, value)

    async def async_hold_battery(self) -> None:
        """Hold battery in standby (prevent covering home load in cheap zone).

        Switches to Back Up mode (SolaX holds battery and covers home from grid)
        and resets manual charging if active.
        """
        _LOGGER.debug("SolaX: Executing HOLD BATTERY (Standby)")
        if self._select_manual_mode:
            await self._safe_select_option(self._select_manual_mode, STOP_OPTIONS)

        if self._select_charger_use_mode:
            await self._safe_select_option(self._select_charger_use_mode, BACK_UP_OPTIONS)

    async def async_self_consumption(self) -> None:
        """Restore normal self-consumption (automatic home balancing from PV/Battery)."""
        _LOGGER.debug("SolaX: Executing SELF CONSUMPTION")
        if self._select_manual_mode:
            await self._safe_select_option(self._select_manual_mode, STOP_OPTIONS)

        if self._select_charger_use_mode:
            await self._safe_select_option(self._select_charger_use_mode, SELF_USE_OPTIONS)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit in Watts."""
        _LOGGER.debug("SolaX: Executing FORCE CHARGE (%d W)", power_w)
        target_a = self._power_to_amperes(power_w)
        if self._number_charge_current:
            await self._safe_set_number(self._number_charge_current, target_a, deadband=0.5)

        if self._select_manual_mode:
            if self._select_charger_use_mode:
                await self._safe_select_option(self._select_charger_use_mode, MANUAL_OPTIONS)
            await self._safe_select_option(self._select_manual_mode, FORCE_CHARGE_OPTIONS)
        else:
            if self._select_charger_use_mode:
                await self._safe_select_option(self._select_charger_use_mode, BACK_UP_OPTIONS)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge the battery to grid at the specified power limit (RCE Arbitrage)."""
        _LOGGER.debug("SolaX: Executing EXPORT TO GRID / ARBITRAGE (%d W)", power_w)
        target_a = self._power_to_amperes(power_w)
        if self._number_discharge_current:
            await self._safe_set_number(self._number_discharge_current, target_a, deadband=0.5)

        if self._select_manual_mode:
            if self._select_charger_use_mode:
                await self._safe_select_option(self._select_charger_use_mode, MANUAL_OPTIONS)
            await self._safe_select_option(
                self._select_manual_mode,
                ("force discharge", "force_discharge", "forced discharge", "forced_discharge"),
            )
        elif self._select_charger_use_mode:
            await self._safe_select_option(self._select_charger_use_mode, FEED_IN_OPTIONS)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export is permitted."""
        pass

    async def async_apply_standby_prevention(self) -> None:
        """Heartbeat / Standby keepalive."""
        pass

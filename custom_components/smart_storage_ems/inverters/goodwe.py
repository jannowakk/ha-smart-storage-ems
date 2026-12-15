"""GoodWe ET / ES Inverter Driver for Smart Storage EMS."""

import asyncio
import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_NUMBER_EMS_POWER_LIMIT,
    CONF_NUMBER_EXPORT_LIMIT,
    CONF_SELECT_EMS_MODE,
    CONF_SELECT_INVERTER_MODE,
    DEFAULT_MAX_POWER_LIMIT,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)


class GoodWeInverter(BaseInverter):
    """Driver for GoodWe Hybrid Inverters via local Home Assistant GoodWe integration."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_ems_mode = config.get(CONF_SELECT_EMS_MODE)
        self._select_inverter_mode = config.get(CONF_SELECT_INVERTER_MODE)
        self._number_ems_power_limit = config.get(CONF_NUMBER_EMS_POWER_LIMIT)
        self._number_export_limit = config.get(CONF_NUMBER_EXPORT_LIMIT)
        self._export_limit_verified: bool = False

    async def _async_set_select(self, entity_id: str | None, option: str) -> bool:
        """Helper to call select.select_option safely. Returns True if a write occurred."""
        if not entity_id or not self.hass.states.get(entity_id):
            _LOGGER.warning("GoodWe: Entity %s not found in Home Assistant", entity_id)
            return False

        current_state = self.hass.states.get(entity_id)
        if current_state and current_state.state == option:
            _LOGGER.debug("GoodWe: Entity %s already in option %s", entity_id, option)
            return False

        _LOGGER.info("GoodWe: Setting %s -> %s", entity_id, option)
        if not await self._call_inverter_service(
            "select",
            "select_option",
            {"entity_id": entity_id, "option": option},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, option)
        return True

    async def _async_set_number(
        self, entity_id: str | None, value: float, force: bool = False, deadband: float = 100.0
    ) -> bool:
        """Helper to call number.set_value safely. Returns True if a write occurred."""
        if not entity_id or not self.hass.states.get(entity_id):
            return False

        if not force:
            current_state = self.hass.states.get(entity_id)
            try:
                if current_state and abs(float(current_state.state) - float(value)) < deadband:
                    _LOGGER.debug(
                        "GoodWe: Entity %s current value %s within deadband (%.1fW) of %s. Skipping write.",
                        entity_id,
                        current_state.state,
                        deadband,
                        value,
                    )
                    return False
            except (ValueError, TypeError):
                pass

        _LOGGER.info("GoodWe: Setting %s -> %s", entity_id, value)
        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": value},
            blocking=True,
        ):
            return False
        self._record_write(entity_id, value)
        return True

    async def async_hold_battery(self) -> None:
        """Put battery into standby (mode: general, ems: battery_standby)."""
        _LOGGER.debug("GoodWe: Executing HOLD BATTERY (battery_standby)")
        await self._async_set_select(self._select_inverter_mode, "general")
        await self._async_set_select(self._select_ems_mode, "battery_standby")

    def _resolve_self_consumption_mode(self) -> str:
        """Resolve self-consumption inverter mode from entity options.

        Standard GoodWe ET/ES models expose 'self_use', while newer G20 series
        (e.g. GW6K-ETA-G20) expose 'general' without 'self_use'.
        """
        if self._select_inverter_mode:
            inv_st = self.hass.states.get(self._select_inverter_mode)
            if inv_st:
                options = inv_st.attributes.get("options") or []
                if options and "self_use" not in options and "general" in options:
                    return "general"
        return "self_use"

    async def async_self_consumption(self) -> None:
        """Put inverter into normal self-use mode (mode: self_use/general, ems: auto)."""
        target_mode = self._resolve_self_consumption_mode()
        _LOGGER.debug("GoodWe: Executing SELF CONSUMPTION (%s/auto)", target_mode)
        await self._async_set_select(self._select_inverter_mode, target_mode)
        await self._async_set_select(self._select_ems_mode, "auto")

    def is_in_self_consumption(self) -> bool:
        """Return True when GoodWe inverter is already in self_use (or general on G20) / auto mode."""
        ems_st = self.hass.states.get(self._select_ems_mode) if self._select_ems_mode else None
        inv_st = self.hass.states.get(self._select_inverter_mode) if self._select_inverter_mode else None
        expected_mode = self._resolve_self_consumption_mode()
        if ems_st and ems_st.state != "auto":
            return False
        if inv_st and inv_st.state != expected_mode:
            return False
        return bool(ems_st or inv_st)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge battery from grid/PV with power limit."""
        clamped_power = min(DEFAULT_MAX_POWER_LIMIT, max(100, int(round(power_w / 100.0) * 100)))
        _LOGGER.info("GoodWe: Executing FORCE CHARGE (%dW)", clamped_power)
        mode_changed = False
        if await self._async_set_select(self._select_inverter_mode, "general"):
            mode_changed = True
        if await self._async_set_select(self._select_ems_mode, "charge_battery"):
            mode_changed = True

        # Only force write power limit if the mode actually changed.
        # If mode was already charge_battery, only write if power changed beyond deadband (100W).
        if mode_changed:
            await asyncio.sleep(1.0)
            await self._async_set_number(self._number_ems_power_limit, clamped_power, force=True)
        else:
            await self._async_set_number(self._number_ems_power_limit, clamped_power, force=False, deadband=100.0)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge battery to grid with power limit."""
        clamped_power = min(DEFAULT_MAX_POWER_LIMIT, max(100, int(round(power_w / 100.0) * 100)))
        _LOGGER.info("GoodWe: Executing EXPORT TO GRID (%dW)", clamped_power)
        mode_changed = False
        if await self._async_set_select(self._select_inverter_mode, "general"):
            mode_changed = True
        if await self._async_set_select(self._select_ems_mode, "export_ac"):
            mode_changed = True

        if mode_changed:
            await asyncio.sleep(1.0)
            await self._async_set_number(self._number_ems_power_limit, clamped_power, force=True)
        else:
            await self._async_set_number(self._number_ems_power_limit, clamped_power, force=False, deadband=100.0)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export limit is set high enough (verified once per session)."""
        if self._export_limit_verified or not self._number_export_limit:
            return
        state = self.hass.states.get(self._number_export_limit)
        if state:
            try:
                current_val = float(state.state)
                if current_val < min_limit:
                    _LOGGER.info(
                        "GoodWe: Restoring export limit from %s to %s",
                        current_val,
                        min_limit,
                    )
                    if not await self._async_set_number(self._number_export_limit, min_limit, deadband=10.0):
                        return
                self._export_limit_verified = True
            except (ValueError, TypeError):
                pass

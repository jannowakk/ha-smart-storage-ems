"""Hoymiles HIT-(5-20)L-G3 Hybrid Inverter Driver for Smart Storage EMS."""

import asyncio
import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_RATED_POWER,
    CONF_HOYMILES_SELECT_EMS_MODE,
    DEFAULT_HOYMILES_RATED_POWER,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Canonical EMS Modes for Hoymiles HIT-G3
HOYMILES_MODE_SELF_USE = "Autokonsumpcja (Self-Use)"
HOYMILES_MODE_GRID_CHARGE = "Ładowanie z sieci"
HOYMILES_MODE_GRID_DISCHARGE = "Rozładowanie do sieci"
HOYMILES_MODE_OFF_GRID = "Off-Grid"

# Aliases for robust matching across language / raw keys
SELF_USE_OPTIONS = {"autokonsumpcja (self-use)", "self_use", "self-use", "autokonsumpcja"}
GRID_CHARGE_OPTIONS = {"ładowanie z sieci", "grid_charge", "grid charge"}
GRID_DISCHARGE_OPTIONS = {"rozładowanie do sieci", "grid_discharge", "grid discharge"}


class HoymilesInverter(BaseInverter):
    """Driver for Hoymiles HIT-(5-20)L-G3 Hybrid Inverters via high-level Home Assistant entities."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._select_ems_mode = config.get(CONF_HOYMILES_SELECT_EMS_MODE)
        self._number_max_charge_power = config.get(CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER)
        self._number_max_discharge_power = config.get(CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER)
        self._number_force_charge_soc = config.get(CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC)
        self._number_force_discharge_soc = config.get(CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC)
        self._last_discharge_power_pct: float | None = None
        self._rated_power = float(
            config.get(CONF_HOYMILES_RATED_POWER) or DEFAULT_HOYMILES_RATED_POWER
        )

    def _power_to_percent(self, power_w: int) -> float:
        """Convert power in Watts to percentage of rated inverter power (0.0% to 100.0%)."""
        if self._rated_power <= 0:
            return 100.0
        pct = round((power_w / self._rated_power) * 100.0, 1)
        return min(100.0, max(0.0, pct))

    def _find_matching_option(self, entity_id: str, candidates: tuple[str, ...] | list[str] | set[str]) -> str | None:
        """Find the matching option string from the entity's available options attribute."""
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

    async def _safe_select_option(self, entity_id: str, candidates: tuple[str, ...] | list[str] | set[str]) -> None:
        """Select an option matching one of the candidate strings."""
        state = self.hass.states.get(entity_id)
        current = state.state.lower() if state else ""
        if current in candidates:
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
        """Set a number entity value if changed."""
        state = self.hass.states.get(entity_id)
        if state:
            try:
                curr_val = float(state.state)
                if abs(curr_val - value) < 0.5:
                    return
            except (ValueError, TypeError):
                pass

        _LOGGER.info("Setting Hoymiles %s value to %.1f", entity_id, value)
        if not await self._call_inverter_service(
            "number",
            "set_value",
            {"entity_id": entity_id, "value": value},
            blocking=True,
        ):
            return
        self._record_write(entity_id, value)

    async def async_hold_battery(self) -> None:
        """Hold battery by entering self-use or zeroing charge/discharge power limits."""
        # In Hoymiles HIT, holding the battery at 0 W can be done cleanly by setting
        # Max Charge Power to 0% and Max Discharge Power to 0% in Self-Use mode,
        # or switching to Self-Use.
        if self._number_max_discharge_power:
            st = self.hass.states.get(self._number_max_discharge_power)
            if st is not None:
                try:
                    cur = float(st.state)
                    if cur > 0.0:
                        self._last_discharge_power_pct = cur
                except (ValueError, TypeError):
                    pass
            await self._safe_set_number(self._number_max_discharge_power, 0.0)
        if self._number_max_charge_power:
            await self._safe_set_number(self._number_max_charge_power, 0.0)
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)

    async def async_self_consumption(self) -> None:
        """Restore standard self-consumption mode with preserved discharge cap."""
        if self._number_max_charge_power:
            await self._safe_set_number(self._number_max_charge_power, 100.0)
        if self._number_max_discharge_power:
            await self._safe_set_number(
                self._number_max_discharge_power,
                self._last_discharge_power_pct or 100.0,
            )
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit."""
        pct = self._power_to_percent(power_w)
        # Ensure target SoC is set high (100%) so charging doesn't stop prematurely
        if self._number_force_charge_soc:
            await self._safe_set_number(self._number_force_charge_soc, 100.0)
        if self._number_max_charge_power:
            await self._safe_set_number(self._number_max_charge_power, pct)
        if self._number_max_discharge_power:
            # Restore discharge limit only if frozen at 0% by HOLD (keep user limits)
            st = self.hass.states.get(self._number_max_discharge_power)
            try:
                frozen = st is not None and float(st.state) <= 1.0
            except (ValueError, TypeError):
                frozen = False
            if frozen:
                await self._safe_set_number(
                    self._number_max_discharge_power,
                    self._last_discharge_power_pct or 100.0,
                )
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, GRID_CHARGE_OPTIONS)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge battery to grid at specified power limit."""
        pct = self._power_to_percent(power_w)
        # Ensure target discharge cut-off respects dynamic min SoC
        if self._number_force_discharge_soc:
            cutoff_soc = max(10.0, min(90.0, float(self.dynamic_min_soc_pct)))
            await self._safe_set_number(self._number_force_discharge_soc, cutoff_soc)
        if self._number_max_discharge_power:
            await self._safe_set_number(self._number_max_discharge_power, pct)
        if self._select_ems_mode:
            await self._safe_select_option(self._select_ems_mode, GRID_DISCHARGE_OPTIONS)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export is allowed."""
        # For Hoymiles, discharge power limit handles export rate.
        pass

    async def async_on_offgrid(self) -> None:
        """Emergency failsafe on blackout: immediately restore full discharge capability for EPS."""
        _LOGGER.warning("Hoymiles: Grid outage detected! Restoring discharge limit to 100% for EPS.")
        # Each step is attempted independently so one failure cannot block unlocking.
        if self._number_max_discharge_power:
            try:
                await self._safe_set_number(
                    self._number_max_discharge_power,
                    self._last_discharge_power_pct or 100.0,
                )
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Hoymiles off-grid: failed to restore discharge limit: %s", err)
        if self._select_ems_mode:
            try:
                await self._safe_select_option(self._select_ems_mode, SELF_USE_OPTIONS)
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Hoymiles off-grid: failed to select self-use: %s", err)

    async def async_apply_standby_prevention(self) -> None:
        """Keep battery alive in standby if needed."""
        pass

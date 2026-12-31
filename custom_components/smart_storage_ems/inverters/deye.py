"""Deye / SunSynk / Sol-Ark Hybrid Inverter Driver for Smart Storage EMS."""

import asyncio
import logging
from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    CONF_BASE_MIN_SOC,
    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
    CONF_DEYE_HOLD_MODE,
    CONF_DEYE_MAX_DISCHARGE_CURRENT,
    CONF_DEYE_MAX_GRID_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
    CONF_DEYE_NUMBER_TOU_SOC,
    CONF_DEYE_SELECT_WORK_MODE,
    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
    CONF_DEYE_SWITCH_GRID_CHARGE,
    CONF_DEYE_SWITCH_SELL_SOLAR,
    DEFAULT_BASE_MIN_SOC,
    DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_DEYE_HOLD_MODE,
    DEFAULT_DEYE_MAX_CURRENT,
    DEYE_HOLD_MODE_TOU_SOC,
)
from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)

# Case-insensitive option preferences when CONF_DEYE_SWITCH_GRID_CHARGE points to a select entity
# (e.g. ha-solarman `select.inverter_program_1_charging` with options: disabled, grid, generator, both)
DEYE_GRID_CHARGE_SELECT_ON_OPTIONS: tuple[str, ...] = (
    "grid",
    "grid charge",
    "grid_charge",
    "enabled",
    "enable",
    "on",
    "true",
)
DEYE_GRID_CHARGE_SELECT_OFF_OPTIONS: tuple[str, ...] = (
    "disabled",
    "disable",
    "off",
    "none",
    "false",
)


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
        self._hold_mode = str(config.get(CONF_DEYE_HOLD_MODE) or DEFAULT_DEYE_HOLD_MODE)
        self._number_tou_soc = config.get(CONF_DEYE_NUMBER_TOU_SOC)
        self._configured_max_discharge_current = self._parse_positive_float(
            config.get(CONF_DEYE_MAX_DISCHARGE_CURRENT)
        )
        self._configured_max_grid_charge_current = self._parse_positive_float(
            config.get(CONF_DEYE_MAX_GRID_CHARGE_CURRENT)
        )
        raw_base_soc = config.get(CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC)
        try:
            base_soc_f = float(raw_base_soc)
            self._default_tou_soc = round(base_soc_f * 100.0 if base_soc_f <= 1.0 else base_soc_f, 1)
        except (ValueError, TypeError):
            self._default_tou_soc = 20.0
        self._last_discharge_current_cap: float | None = self._configured_max_discharge_current
        self._last_tou_soc: float | None = None
        self._last_self_consumption_mode: str | None = None

    @staticmethod
    def _parse_positive_float(raw: Any) -> float | None:
        if raw is None or raw == "":
            return None
        try:
            val = float(raw)
            return val if val > 0.0 else None
        except (ValueError, TypeError):
            return None

    def _use_tou_soc_hold(self) -> bool:
        """Return True when EPS-safe Time of Use SOC hold is active and configured."""
        return self._hold_mode == DEYE_HOLD_MODE_TOU_SOC and bool(self._number_tou_soc)

    def _get_restore_tou_soc(self) -> float:
        """Return safe ToU SOC floor to restore after HOLD (respecting active dynamic/winter reserve)."""
        floor_soc = (
            self.dynamic_min_soc_pct
            if (self.dynamic_min_soc_pct is not None and 5.0 <= self.dynamic_min_soc_pct < 95.0)
            else self._default_tou_soc
        )
        if self._last_tou_soc is not None and self._last_tou_soc < 95.0:
            return max(self._last_tou_soc, floor_soc)
        return floor_soc

    def _get_restore_discharge_current(self) -> float:
        """Return authoritative discharge current cap to restore after HOLD or Off-Grid."""
        if self._configured_max_discharge_current is not None:
            return self._configured_max_discharge_current
        if self._last_discharge_current_cap is not None and self._last_discharge_current_cap > 5.0:
            return self._last_discharge_current_cap
        return self._get_entity_max_current(self._number_discharge_current)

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
        entity_max = self._get_entity_max_current(entity_id)
        effective_max = (
            min(float(max_current), entity_max)
            if max_current is not None
            else entity_max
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
            if not await self._call_inverter_service(
                "select",
                "select_option",
                {"entity_id": entity_id, "option": target_option},
                blocking=True,
            ):
                return False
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

        _LOGGER.error("Deye: Failed to verify %s -> %s after 2 attempts", entity_id, target_option)
        return False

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
            if not await self._call_inverter_service("switch", service, {"entity_id": entity_id}, blocking=True):
                return False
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

        _LOGGER.error("Deye: Failed to verify switch %s -> %s after 2 attempts", entity_id, target_state)
        return False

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
            if not await self._call_inverter_service(
                "number",
                "set_value",
                {"entity_id": entity_id, "value": value},
                blocking=True,
            ):
                return False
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

        _LOGGER.error("Deye: Failed to verify number %s -> %.1f A after 2 attempts", entity_id, value)
        return False

    async def _async_set_grid_charge(self, turn_on: bool) -> bool:
        """Enable or disable grid charging via either switch.* or select.* (e.g. program_1_charging)."""
        entity_id = self._switch_grid_charge
        if not entity_id:
            return False

        if not entity_id.startswith("select."):
            return await self._async_set_switch(entity_id, turn_on)

        state = self.hass.states.get(entity_id)
        if not state:
            _LOGGER.warning("Deye: Grid charge select entity %s not found in Home Assistant", entity_id)
            return False

        available_options = state.attributes.get("options") or []
        prefs = DEYE_GRID_CHARGE_SELECT_ON_OPTIONS if turn_on else DEYE_GRID_CHARGE_SELECT_OFF_OPTIONS

        target_option: str | None = None
        if available_options:
            lower_map = {str(opt).strip().lower(): str(opt) for opt in available_options}
            for pref in prefs:
                if pref in lower_map:
                    target_option = lower_map[pref]
                    break
            if target_option is None:
                _LOGGER.error(
                    "Deye: Grid charge select %s has no matching %s option in %r; refusing write",
                    entity_id,
                    "ON" if turn_on else "OFF",
                    available_options,
                )
                return False
        else:
            target_option = "grid" if turn_on else "disabled"

        if str(state.state).strip().lower() == target_option.strip().lower():
            _LOGGER.debug("Deye: Grid charge select %s already %s", entity_id, state.state)
            return False

        return await self._async_set_select(entity_id, [target_option])

    async def async_on_offgrid(self) -> None:
        """Emergency Off-Grid hook: immediately unlock discharge current if frozen at 0A."""
        if self._number_discharge_current:
            cur_state = self.hass.states.get(self._number_discharge_current)
            cur_val: float | None = None
            if cur_state:
                try:
                    cur_val = float(cur_state.state)
                except (ValueError, TypeError):
                    cur_val = None
            if cur_val is not None and cur_val <= 5.0:
                restore_current = self._get_restore_discharge_current()
                _LOGGER.warning(
                    "Deye Off-Grid Safety: Discharge current was frozen at %.1f A! Unlocking to %.1f A for EPS.",
                    cur_val,
                    restore_current,
                )
                await self._async_set_number(
                    self._number_discharge_current, restore_current, deadband=1.0, force=True
                )
        await self._async_set_grid_charge(False)

    async def async_hold_battery(self) -> None:
        """Put battery into standby (EPS-safe ToU SOC = 100% if enabled, else discharge current = 0A)."""
        if self._use_tou_soc_hold():
            _LOGGER.debug("Deye: Executing EPS-safe HOLD BATTERY (ToU SOC = 100%%, Grid Charge OFF)")
            state = self.hass.states.get(self._number_tou_soc)
            if state:
                try:
                    cur_soc = float(state.state)
                    if cur_soc < 95.0:
                        self._last_tou_soc = cur_soc
                except (ValueError, TypeError):
                    pass
            await self._async_set_grid_charge(False)
            await self._async_set_number(self._number_tou_soc, 100.0, deadband=1.0, force=False)
            return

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

        await self._async_set_number(self._number_discharge_current, 0.0, deadband=0.5, force=False)
        # Disable forced grid charging switch if active
        await self._async_set_grid_charge(False)

    async def async_self_consumption(self) -> None:
        """Put inverter into normal self-consumption (preserve user's discharge cap and Zero Export mode)."""
        _LOGGER.debug("Deye: Executing SELF CONSUMPTION")
        # 1. If EPS-safe ToU SOC hold is enabled, unfreeze ToU SOC when frozen (>=95%)
        if self._use_tou_soc_hold():
            tou_state = self.hass.states.get(self._number_tou_soc)
            tou_val: float | None = None
            if tou_state:
                try:
                    tou_val = float(tou_state.state)
                except (ValueError, TypeError):
                    tou_val = None
            if tou_val is not None and tou_val < 95.0:
                self._last_tou_soc = tou_val
            else:
                restore_soc = self._get_restore_tou_soc()
                await self._async_set_number(self._number_tou_soc, restore_soc, deadband=1.0)

        # 2. Preserve user's existing discharge current cap (>5A), or restore it if currently frozen (<=5A)
        if self._number_discharge_current:
            cur_state = self.hass.states.get(self._number_discharge_current)
            cur_val: float | None = None
            if cur_state:
                try:
                    cur_val = float(cur_state.state)
                except (ValueError, TypeError):
                    cur_val = None

            if cur_val is not None and cur_val > 5.0:
                # Inverter is already un-frozen with user's configured discharge limit (e.g. 200A / 350A) -> preserve!
                self._last_discharge_current_cap = cur_val
                _LOGGER.debug(
                    "Deye: Discharge current already active (%.1f A). Preserving user limit.",
                    cur_val,
                )
            else:
                restore_current = self._get_restore_discharge_current()
                await self._async_set_number(self._number_discharge_current, restore_current, deadband=2.0)
        # 3. Ensure grid charging switch is off during standard self-consumption
        await self._async_set_grid_charge(False)
        # 4. Preserve user's Zero Export mode (Zero Export To Load vs Zero Export To CT)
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
        """Force charge battery from grid at calculated target current in Amperes (respecting user cap)."""
        target_amperes = self._power_to_amperes(
            power_w,
            max_current=self._configured_max_grid_charge_current,
            entity_id=self._number_charge_current,
        )
        _LOGGER.info("Deye: Executing FORCE CHARGE (%d W -> %.1f A)", power_w, target_amperes)

        # 1. If previous HOLD zeroed discharge current (legacy 0A strategy), restore nominal discharge current
        if not self._use_tou_soc_hold() and self._number_discharge_current:
            cur_state = self.hass.states.get(self._number_discharge_current)
            frozen = False
            try:
                frozen = cur_state is not None and float(cur_state.state) <= 1.0
            except (ValueError, TypeError):
                frozen = False
            if frozen:
                target_restore = self._get_restore_discharge_current()
                await self._async_set_number(self._number_discharge_current, target_restore, deadband=5.0)

        # 2. If using ToU SOC control, ensure ToU target SOC allows grid charging up to 100%
        if self._use_tou_soc_hold():
            tou_state = self.hass.states.get(self._number_tou_soc)
            if tou_state:
                try:
                    cur_soc = float(tou_state.state)
                    if cur_soc < 95.0:
                        self._last_tou_soc = cur_soc
                except (ValueError, TypeError):
                    pass
            await self._async_set_number(self._number_tou_soc, 100.0, deadband=1.0, force=False)
        # 2. Enable Grid Charge switch
        await self._async_set_grid_charge(True)
        # 3. Set grid charge current
        await self._async_set_number(self._number_charge_current, target_amperes, deadband=2.0)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge battery to grid (arbitrage / export)."""
        target_amperes = self._power_to_amperes(power_w, entity_id=self._number_discharge_current)
        _LOGGER.info("Deye: Executing EXPORT TO GRID (%d W -> %.1f A)", power_w, target_amperes)

        # 1. Disable grid charge & unfreeze ToU SOC if active
        await self._async_set_grid_charge(False)
        if self._use_tou_soc_hold():
            restore_soc = max(10.0, min(90.0, float(self.dynamic_min_soc_pct)))
            await self._async_set_number(self._number_tou_soc, restore_soc, deadband=1.0, force=False)
        # 2. Allow Export mode in work mode (Selling First / Export First for Deye/SunSynk/Solarman)
        await self._async_set_select(
            self._select_work_mode,
            ["Selling First", "Export First", "Selling", "Solar Sell", "Allow Export"],
        )
        # 3. Ensure Sell Solar switch is enabled if present
        await self._async_set_switch(self._switch_sell_solar, True)
        # 4. Set discharge current limit to match target export power
        await self._async_set_number(self._number_discharge_current, target_amperes, deadband=2.0)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure export is allowed (sell solar active)."""
        if self._switch_sell_solar:
            await self._async_set_switch(self._switch_sell_solar, True)

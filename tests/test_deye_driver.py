"""Unit tests for Deye / SunSynk Inverter HAL Driver."""

import asyncio
from unittest.mock import AsyncMock, MagicMock
from custom_components.smart_storage_ems.const import (
    CONF_ALLOW_BATTERY_EXPORT,
    CONF_BASE_MIN_SOC,
    CONF_BINARY_SENSOR_OFFGRID,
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
    CONF_INVERT_OFFGRID_SENSOR,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_SOC,
    DEYE_HOLD_MODE_TOU_SOC,
)
from custom_components.smart_storage_ems.inverters.deye import DeyeInverter


def test_deye_power_to_amperes_conversion():
    """Test power in Watts to current in Amperes conversion."""
    hass = MagicMock()
    config = {
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 50.0,
    }
    inverter = DeyeInverter(hass, config)
    # 2500W at 50V = 50.0A
    assert inverter._power_to_amperes(2500) == 50.0
    # 5000W at 50V = 100.0A (capped at default max 100A)
    assert inverter._power_to_amperes(5000) == 100.0
    # Zero power = 0A
    assert inverter._power_to_amperes(0) == 0.0


def test_deye_hold_battery():
    """Test holding battery freezes discharge current to 0A."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    
    # Mock states
    state_discharge = MagicMock()
    state_discharge.state = "40.0"
    state_grid_charge = MagicMock()
    state_grid_charge.state = "on"
    
    def get_state(entity_id):
        if entity_id == "number.sunsynk_max_discharge_current":
            return state_discharge
        if entity_id == "switch.sunsynk_grid_charge":
            return state_grid_charge
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.sunsynk_max_discharge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.sunsynk_grid_charge",
    }
    inverter = DeyeInverter(hass, config)
    asyncio.run(inverter.async_hold_battery())

    # Check that discharge current was set to 0.0A
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.sunsynk_max_discharge_current", "value": 0.0},
        blocking=True,
    )
    # Check that grid charge switch was turned off
    hass.services.async_call.assert_any_call(
        "switch",
        "turn_off",
        {"entity_id": "switch.sunsynk_grid_charge"},
        blocking=True,
    )
    assert inverter.write_count >= 2


def test_deye_self_consumption():
    """Test self-consumption restores discharge current and sets Zero Export To CT."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_select = MagicMock()
    state_select.state = "Allow Export"
    state_select.attributes = {"options": ["Allow Export", "Zero Export To CT", "Essentials"]}
    
    state_discharge = MagicMock()
    state_discharge.state = "0.0"

    def get_state(entity_id):
        if entity_id == "select.sunsynk_work_mode":
            return state_select
        if entity_id == "number.sunsynk_max_discharge_current":
            return state_discharge
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_SELECT_WORK_MODE: "select.sunsynk_work_mode",
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.sunsynk_max_discharge_current",
    }
    inverter = DeyeInverter(hass, config)
    asyncio.run(inverter.async_self_consumption())

    # Check work mode set to Zero Export To CT
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.sunsynk_work_mode", "option": "Zero Export To CT"},
        blocking=True,
    )


def test_deye_force_charge():
    """Test force charge enables grid charge switch and sets charge current in Amperes."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_grid_charge = MagicMock()
    state_grid_charge.state = "off"
    state_charge_cur = MagicMock()
    state_charge_cur.state = "0.0"

    def get_state(entity_id):
        if entity_id == "switch.sunsynk_grid_charge":
            return state_grid_charge
        if entity_id == "number.sunsynk_max_charge_current":
            return state_charge_cur
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.sunsynk_grid_charge",
        CONF_DEYE_NUMBER_CHARGE_CURRENT: "number.sunsynk_max_charge_current",
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 50.0,
    }
    inverter = DeyeInverter(hass, config)
    # 2500W at 50V = 50.0A
    asyncio.run(inverter.async_charge_battery(2500))

    hass.services.async_call.assert_any_call(
        "switch",
        "turn_on",
        {"entity_id": "switch.sunsynk_grid_charge"},
        blocking=True,
    )
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.sunsynk_max_charge_current", "value": 50.0},
        blocking=True,
    )


def test_deye_preserves_350a_discharge_current_on_startup_and_restore():
    """Startup self-consumption must preserve user's 350A discharge cap and restore 350A after hold."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_select = MagicMock()
    state_select.state = "Zero Export To CT"
    state_select.attributes = {"options": ["Allow Export", "Zero Export To CT"]}

    state_discharge = MagicMock()
    state_discharge.state = "350.0"
    state_discharge.attributes = {"max": 350.0}

    state_grid_charge = MagicMock()
    state_grid_charge.state = "off"

    def get_state(entity_id):
        if entity_id == "select.deye_work_mode":
            return state_select
        if entity_id == "number.deye_max_discharge_current":
            return state_discharge
        if entity_id == "switch.deye_grid_charge":
            return state_grid_charge
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_SELECT_WORK_MODE: "select.deye_work_mode",
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
    }
    inverter = DeyeInverter(hass, config)

    # 1. Startup self-consumption must NOT overwrite 350A with 100A
    asyncio.run(inverter.async_self_consumption())
    assert hass.services.async_call.call_count == 0
    assert inverter._last_discharge_current_cap == 350.0

    # 2. Hold freezes discharge to 0A
    asyncio.run(inverter.async_hold_battery())
    state_discharge.state = "0.0"
    hass.services.async_call.reset_mock()

    # 3. Returning to self-consumption restores 350.0A (NOT 100.0A)
    asyncio.run(inverter.async_self_consumption())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_max_discharge_current", "value": 350.0},
        blocking=True,
    )


def test_deye_high_current_charge_respects_entity_max_attribute():
    """Force charge on high-power Deye (350A max) must not be artificially clamped to 100A."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_grid_charge = MagicMock()
    state_grid_charge.state = "off"
    state_charge_cur = MagicMock()
    state_charge_cur.state = "50.0"
    state_charge_cur.attributes = {"max": 350.0}

    def get_state(entity_id):
        if entity_id == "switch.deye_grid_charge":
            return state_grid_charge
        if entity_id == "number.deye_max_charge_current":
            return state_charge_cur
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_NUMBER_CHARGE_CURRENT: "number.deye_max_charge_current",
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 50.0,
    }
    inverter = DeyeInverter(hass, config)
    # 12000W at 50V = 240.0A (allowed since entity max = 350.0A)
    asyncio.run(inverter.async_charge_battery(12000))
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_max_charge_current", "value": 240.0},
        blocking=True,
    )


def test_deye_tou_soc_hold_eps_safe():
    """EPS-safe ToU SOC hold must set ToU SOC=100% without touching Max Discharge Current (200A)."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_tou_soc = MagicMock()
    state_tou_soc.state = "20.0"
    state_discharge = MagicMock()
    state_discharge.state = "200.0"
    state_discharge.attributes = {"max": 350.0}
    state_grid_charge = MagicMock()
    state_grid_charge.state = "on"
    state_select = MagicMock()
    state_select.state = "Zero Export To Load"
    state_select.attributes = {"options": ["Zero Export To Load", "Zero Export To CT", "Export First"]}

    def get_state(entity_id):
        mapping = {
            "number.deye_tou_soc": state_tou_soc,
            "number.deye_max_discharge_current": state_discharge,
            "switch.deye_grid_charge": state_grid_charge,
            "select.deye_work_mode": state_select,
        }
        return mapping.get(entity_id)

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_HOLD_MODE: DEYE_HOLD_MODE_TOU_SOC,
        CONF_DEYE_NUMBER_TOU_SOC: "number.deye_tou_soc",
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_SELECT_WORK_MODE: "select.deye_work_mode",
        CONF_BASE_MIN_SOC: 0.20,
    }
    inverter = DeyeInverter(hass, config)

    # 1. HOLD via ToU SOC sets 100%, turns Grid Charge OFF, and NEVER writes to max_discharge_current
    asyncio.run(inverter.async_hold_battery())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_tou_soc", "value": 100.0},
        blocking=True,
    )
    hass.services.async_call.assert_any_call(
        "switch",
        "turn_off",
        {"entity_id": "switch.deye_grid_charge"},
        blocking=True,
    )
    for call in hass.services.async_call.call_args_list:
        assert call.args[2].get("entity_id") != "number.deye_max_discharge_current"

    # 2. Simulate inverter updated to 100% ToU SOC; returning to self_consumption restores 20.0%
    state_tou_soc.state = "100.0"
    state_grid_charge.state = "off"
    hass.services.async_call.reset_mock()

    asyncio.run(inverter.async_self_consumption())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_tou_soc", "value": 20.0},
        blocking=True,
    )


def test_deye_configured_max_discharge_and_grid_charge_caps():
    """Restart during 0A hold must restore configured 200A (not 350A entity max), and grid charge must cap at 40A."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_discharge = MagicMock()
    state_discharge.state = "0.0"
    state_discharge.attributes = {"max": 350.0}

    state_charge = MagicMock()
    state_charge.state = "10.0"
    state_charge.attributes = {"max": 200.0}

    state_grid_charge = MagicMock()
    state_grid_charge.state = "off"

    state_select = MagicMock()
    state_select.state = "Zero Export To Load"
    state_select.attributes = {"options": ["Zero Export To Load", "Zero Export To CT"]}

    def get_state(entity_id):
        mapping = {
            "number.deye_max_discharge_current": state_discharge,
            "number.deye_grid_charge_current": state_charge,
            "switch.deye_grid_charge": state_grid_charge,
            "select.deye_work_mode": state_select,
        }
        return mapping.get(entity_id)

    hass.states.get = MagicMock(side_effect=get_state)

    # Fresh DeyeInverter instance simulates HA restart while inverter is frozen at 0A
    config = {
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_NUMBER_CHARGE_CURRENT: "number.deye_grid_charge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_SELECT_WORK_MODE: "select.deye_work_mode",
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 50.0,
        CONF_DEYE_MAX_DISCHARGE_CURRENT: 200.0,
        CONF_DEYE_MAX_GRID_CHARGE_CURRENT: 40.0,
    }
    inverter = DeyeInverter(hass, config)

    # 1. Self-consumption restores configured 200.0A (NOT 350.0A)
    asyncio.run(inverter.async_self_consumption())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_max_discharge_current", "value": 200.0},
        blocking=True,
    )

    # 2. Force charge 5000W at 50V = 100A requested, but strictly capped at user's 40.0A limit
    hass.services.async_call.reset_mock()
    asyncio.run(inverter.async_charge_battery(5000))
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_grid_charge_current", "value": 40.0},
        blocking=True,
    )


def test_deye_offgrid_unlocks_frozen_discharge_current():
    """Off-Grid hook must immediately unlock frozen 0A discharge current to user's 200A cap."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_discharge = MagicMock()
    state_discharge.state = "0.0"
    state_discharge.attributes = {"max": 350.0}
    state_grid_charge = MagicMock()
    state_grid_charge.state = "on"

    def get_state(entity_id):
        if entity_id == "number.deye_max_discharge_current":
            return state_discharge
        if entity_id == "switch.deye_grid_charge":
            return state_grid_charge
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_MAX_DISCHARGE_CURRENT: 200.0,
    }
    inverter = DeyeInverter(hass, config)

    asyncio.run(inverter.async_on_offgrid())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_max_discharge_current", "value": 200.0},
        blocking=True,
    )
    hass.services.async_call.assert_any_call(
        "switch",
        "turn_off",
        {"entity_id": "switch.deye_grid_charge"},
        blocking=True,
    )

    # When already unlocked (200A) and grid_charge off -> zero writes
    state_discharge.state = "200.0"
    state_grid_charge.state = "off"
    hass.services.async_call.reset_mock()
    asyncio.run(inverter.async_on_offgrid())
    assert hass.services.async_call.call_count == 0


def test_coordinator_offgrid_unlock_and_battery_export_block():
    """Coordinator must call async_on_offgrid on Off-Grid and block battery export when allow_battery_export=False."""
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

    hass = MagicMock()
    states = {
        "binary_sensor.deye_ac_grid_relay": MagicMock(state="off"),  # inverted: off = Off-Grid
        "sensor.p_batt_forecast": MagicMock(state="3000.0"),
        "sensor.p_grid_forecast": MagicMock(state="-2500.0"),
        "sensor.battery_soc": MagicMock(state="80.0"),
        "sensor.house_load": MagicMock(state="500.0"),
    }
    hass.states.get = MagicMock(side_effect=lambda eid: states.get(eid))

    config = {
        CONF_BINARY_SENSOR_OFFGRID: "binary_sensor.deye_ac_grid_relay",
        CONF_INVERT_OFFGRID_SENSOR: True,
        CONF_SENSOR_SOC: "sensor.battery_soc",
        CONF_SENSOR_LOAD_POWER: "sensor.house_load",
        CONF_ALLOW_BATTERY_EXPORT: False,
    }
    coord = SmartStorageCoordinator(hass, config)
    coord.check_critical_contracts = MagicMock(return_value=True)
    coord._notify_coordinator_update = MagicMock()
    coord.inverter = MagicMock()
    coord.inverter.async_on_offgrid = AsyncMock()
    coord.inverter.async_export_to_grid = AsyncMock()
    coord.inverter.async_self_consumption = AsyncMock()
    coord._dynamic_min_soc = 0.20

    # 1. Off-Grid active -> invokes async_on_offgrid() before halting
    asyncio.run(coord.async_enforce_plan())
    coord.inverter.async_on_offgrid.assert_awaited_once()
    coord.inverter.async_export_to_grid.assert_not_awaited()

    # 2. Grid restored (on) -> EMHASS wants battery export, but allow_battery_export=False blocks it -> self_consumption
    states["binary_sensor.deye_ac_grid_relay"].state = "on"
    coord.inverter.async_on_offgrid.reset_mock()
    asyncio.run(coord.async_enforce_plan())
    coord.inverter.async_on_offgrid.assert_not_awaited()
    coord.inverter.async_export_to_grid.assert_not_awaited()
    coord.inverter.async_self_consumption.assert_awaited_once()


if __name__ == "__main__":
    test_deye_power_to_amperes_conversion()
    test_deye_hold_battery()
    test_deye_self_consumption()
    test_deye_force_charge()
    print("All Deye unit tests passed successfully!")

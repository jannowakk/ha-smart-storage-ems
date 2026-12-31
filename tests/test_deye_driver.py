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


def test_deye_tou_soc_restores_dynamic_min_soc_after_restart():
    """After HA restart during HOLD (ToU SOC=100%), unfreezing must restore dynamic winter reserve, not 20%."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_tou = MagicMock()
    state_tou.state = "100.0"
    state_grid_charge = MagicMock()
    state_grid_charge.state = "off"
    state_discharge = MagicMock()
    state_discharge.state = "200.0"
    state_discharge.attributes = {"max": 200.0}
    state_work = MagicMock()
    state_work.state = "Zero Export To Load"

    states = {
        "number.deye_tou_soc": state_tou,
        "switch.deye_grid_charge": state_grid_charge,
        "number.deye_max_discharge_current": state_discharge,
        "select.deye_work_mode": state_work,
    }
    hass.states.get = MagicMock(side_effect=lambda eid: states.get(eid))

    config = {
        CONF_DEYE_HOLD_MODE: DEYE_HOLD_MODE_TOU_SOC,
        CONF_DEYE_NUMBER_TOU_SOC: "number.deye_tou_soc",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_SELECT_WORK_MODE: "select.deye_work_mode",
        CONF_BASE_MIN_SOC: 0.20,
    }
    inverter = DeyeInverter(hass, config)
    # Simulate coordinator setting winter dynamic_min_soc = 55% after HA restart (no _last_tou_soc in RAM)
    inverter.set_dynamic_min_soc(0.55)
    assert inverter._last_tou_soc is None

    asyncio.run(inverter.async_self_consumption())
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.deye_tou_soc", "value": 55.0},
        blocking=True,
    )


def test_select_operation_mode_restore_entity():
    """SmartStorageModeSelect must restore manual HOLD mode across HA restarts."""
    from custom_components.smart_storage_ems.select import SmartStorageModeSelect
    from custom_components.smart_storage_ems.const import OPERATION_MODE_AUTO, OPERATION_MODE_HOLD

    coord = MagicMock()
    coord.operation_mode = OPERATION_MODE_AUTO
    entry = MagicMock()
    entry.entry_id = "test_entry_select"

    sel = SmartStorageModeSelect(coord, entry)
    sel.async_get_last_state = AsyncMock(return_value=MagicMock(state=OPERATION_MODE_HOLD))
    asyncio.run(sel.async_added_to_hass())
    assert coord.operation_mode == OPERATION_MODE_HOLD


def test_decision_economics_flat_weekend_and_48h_lookahead():
    """Flat 24h weekend must look ahead to 48h peak or show neutral flat-tariff summary."""
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

    hass = MagicMock()
    hass.states.get = MagicMock(return_value=MagicMock(state="52.0"))
    coord = SmartStorageCoordinator(hass, {})
    coord._last_ems_action = "Oszczędzanie Baterii (Standby)"
    coord._buy_prices_start_iso = "2026-12-06T12:00:00+01:00"

    # Case 1: Flat 24h (0.62), peak in 2nd day (Monday 07:00 = idx 38? No, 12:00 + 48*30m = next day 12:00, put peak at idx 50 = tomorrow 13:00)
    coord._buy_prices = [0.62] * 50 + [1.49] * 10 + [0.62] * 36
    econ = coord.get_decision_economics()
    assert "jutro 13:00" in econ["summary_pl"]
    assert "1.49" in econ["summary_pl"]
    assert "tomorrow 13:00" in econ["summary_en"]

    # Case 2: Completely flat 48h (e.g. G11 or Saturday morning) -> no fake peak hour
    coord._buy_prices = [0.62] * 96
    econ_flat = coord.get_decision_economics()
    assert "szczyt" not in econ_flat["summary_pl"].lower()
    assert "płaska taryfa" in econ_flat["summary_pl"].lower()
    assert "flat tariff" in econ_flat["summary_en"].lower()


def test_external_min_soc_sensor_storm_fallback_and_mpc_trigger():
    """Issue #5: External Min SoC sensor overrides seasonal floor, preserves storm uplift, falls back safely, and triggers MPC."""
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator
    from custom_components.smart_storage_ems.const import (
        CONF_EXTERNAL_MIN_SOC_ENTITY,
        CONF_WINTER_MIN_SOC,
        CONF_WEATHER_ALERT_ENTITY,
    )

    hass = MagicMock()
    hass.async_create_task = MagicMock()
    states = {
        "sensor.ems_minimalny_soc": MagicMock(state="19"),
        "binary_sensor.imgw_storm": MagicMock(state="off"),
    }
    hass.states.get = MagicMock(side_effect=lambda eid: states.get(eid))

    config = {
        CONF_EXTERNAL_MIN_SOC_ENTITY: "sensor.ems_minimalny_soc",
        CONF_BASE_MIN_SOC: 0.15,
        CONF_WINTER_MIN_SOC: 0.50,
        CONF_WEATHER_ALERT_ENTITY: "binary_sensor.imgw_storm",
    }
    coord = SmartStorageCoordinator(hass, config)
    coord.storm_reserve_enabled = True
    coord._notify_coordinator_update = MagicMock()
    coord.async_enforce_plan = AsyncMock()
    coord.async_run_mpc = AsyncMock()

    # 1. External sensor = 19% -> overrides winter 50%
    assert coord.calculate_dynamic_min_soc() == 0.19

    # 2. Storm active -> preserves weather uplift (+10%, min 30%)
    states["binary_sensor.imgw_storm"].state = "on"
    assert coord.calculate_dynamic_min_soc() == 0.30

    # 3. External sensor unavailable -> safe fallback to seasonal reserve
    states["binary_sensor.imgw_storm"].state = "off"
    states["sensor.ems_minimalny_soc"].state = "unavailable"
    fallback_soc = coord.calculate_dynamic_min_soc()
    assert fallback_soc >= 0.49  # winter_min_soc = 0.50

    # 4. Change triggers enforce_plan + MPC task
    states["sensor.ems_minimalny_soc"].state = "40"
    asyncio.run(coord._async_external_min_soc_changed(MagicMock()))
    assert coord._dynamic_min_soc == 0.40
    coord.async_enforce_plan.assert_awaited_once()
    hass.async_create_task.assert_called_once()


def test_config_flow_safe_float_and_zero_static_sell_price():
    """Issue #6: None/empty config values must fall back safely while preserving explicit 0.0 PLN/kWh."""
    from custom_components.smart_storage_ems.config_flow import _safe_float, _safe_int
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator
    from custom_components.smart_storage_ems.const import (
        CONF_SELL_PRICE_MODE,
        CONF_SELL_PRICE_STATIC,
        SELL_PRICE_MODE_STATIC,
    )

    assert _safe_float({CONF_SELL_PRICE_STATIC: None}, CONF_SELL_PRICE_STATIC, 0.40) == 0.40
    assert _safe_float({CONF_SELL_PRICE_STATIC: ""}, CONF_SELL_PRICE_STATIC, 0.40) == 0.40
    assert _safe_float({CONF_SELL_PRICE_STATIC: 0.0}, CONF_SELL_PRICE_STATIC, 0.40) == 0.0
    assert _safe_float({CONF_SELL_PRICE_STATIC: "0"}, CONF_SELL_PRICE_STATIC, 0.40) == 0.0
    assert _safe_int({"k": None}, "k", 96) == 96
    assert _safe_int({"k": 0}, "k", 96) == 0

    # Coordinator static sell price must also preserve 0.0 and handle None
    hass = MagicMock()
    coord_zero = SmartStorageCoordinator(
        hass,
        {CONF_SELL_PRICE_MODE: SELL_PRICE_MODE_STATIC, CONF_SELL_PRICE_STATIC: 0.0},
    )
    prices_zero = asyncio.run(coord_zero.async_get_sell_prices(horizon=8))
    assert prices_zero == [0.0] * 8

    coord_none = SmartStorageCoordinator(
        hass,
        {CONF_SELL_PRICE_MODE: SELL_PRICE_MODE_STATIC, CONF_SELL_PRICE_STATIC: None},
    )
    prices_none = asyncio.run(coord_none.async_get_sell_prices(horizon=8))
    assert prices_none == [0.40] * 8


if __name__ == "__main__":
    test_deye_power_to_amperes_conversion()
    test_deye_hold_battery()
    test_deye_self_consumption()
    test_deye_force_charge()
    print("All Deye unit tests passed successfully!")


def test_offgrid_enforce_plan_no_deadlock_and_reactive_listener():
    """Off-Grid path inside async_enforce_plan must not re-acquire the inverter lock; listener unlocks EPS."""
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

    hass = MagicMock()
    states = {"binary_sensor.grid": MagicMock(state="off")}
    hass.states.get = MagicMock(side_effect=lambda eid: states.get(eid))
    coord = SmartStorageCoordinator(hass, {CONF_BINARY_SENSOR_OFFGRID: "binary_sensor.grid"})
    coord._notify_coordinator_update = MagicMock()
    coord.inverter = MagicMock()
    coord.inverter.async_on_offgrid = AsyncMock()

    async def scenario():
        await asyncio.wait_for(coord._async_on_offgrid_change(None), timeout=2)
        coord.inverter.async_on_offgrid.assert_not_awaited()

    # Grid ON -> reactive handler goes through enforce_plan (mocked) without hanging
    coord.async_enforce_plan = AsyncMock()
    asyncio.run(scenario())

    coord2 = SmartStorageCoordinator(hass, {CONF_BINARY_SENSOR_OFFGRID: "binary_sensor.grid"})
    coord2._notify_coordinator_update = MagicMock()
    coord2.inverter = MagicMock()
    coord2.inverter.async_on_offgrid = AsyncMock()
    states["binary_sensor.grid"].state = "on"  # not inverted: on == off-grid
    async def off():
        await asyncio.wait_for(coord2._async_on_offgrid_change(None), timeout=2)
        await asyncio.wait_for(coord2.async_enforce_plan(), timeout=2)
    asyncio.run(off())
    assert coord2.inverter.async_on_offgrid.await_count == 2


def test_deye_hold_to_charge_restores_discharge_current_no_attribute_error():
    """HOLD(0A legacy) -> CHARGE must restore discharge current without AttributeError."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_discharge = MagicMock()
    state_discharge.state = "0.0"
    state_discharge.attributes = {"max": 350.0}
    state_charge = MagicMock()
    state_charge.state = "0.0"
    state_gc = MagicMock()
    state_gc.state = "off"
    states = {
        "number.deye_max_discharge_current": state_discharge,
        "number.deye_max_charge_current": state_charge,
        "switch.deye_grid_charge": state_gc,
    }
    hass.states.get = MagicMock(side_effect=lambda e: states.get(e))

    base = {
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.deye_max_discharge_current",
        CONF_DEYE_NUMBER_CHARGE_CURRENT: "number.deye_max_charge_current",
        CONF_DEYE_SWITCH_GRID_CHARGE: "switch.deye_grid_charge",
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 50.0,
    }
    # Case 1: configured cap
    inv = DeyeInverter(hass, {**base, CONF_DEYE_MAX_DISCHARGE_CURRENT: 200.0})
    asyncio.run(inv.async_charge_battery(2500))
    hass.services.async_call.assert_any_call(
        "number", "set_value",
        {"entity_id": "number.deye_max_discharge_current", "value": 200.0},
        blocking=True,
    )
    # Case 2: no configured cap -> fallback to entity max attribute
    hass.services.async_call.reset_mock()
    inv2 = DeyeInverter(hass, base)
    asyncio.run(inv2.async_charge_battery(2500))
    hass.services.async_call.assert_any_call(
        "number", "set_value",
        {"entity_id": "number.deye_max_discharge_current", "value": 350.0},
        blocking=True,
    )


def test_deye_grid_charge_select_program_1_charging_lifecycle():
    """select.inverter_program_1_charging (disabled/grid/generator/both) works across all modes."""
    from unittest.mock import patch

    hass = MagicMock()
    st_select = MagicMock()
    st_select.state = "disabled"
    st_select.attributes = {"options": ["disabled", "grid", "generator", "both"]}

    st_tou = MagicMock()
    st_tou.state = "20.0"

    st_chg = MagicMock()
    st_chg.state = "50.0"
    st_chg.attributes = {"max": 240.0}

    st_dis = MagicMock()
    st_dis.state = "120.0"
    st_dis.attributes = {"max": 240.0}

    st_mode = MagicMock()
    st_mode.state = "Zero Export To CT"
    st_mode.attributes = {"options": ["Export First", "Zero Export To Load", "Zero Export To CT"]}

    states = {
        "select.inverter_program_1_charging": st_select,
        "number.inverter_program_1_soc": st_tou,
        "number.inverter_battery_grid_charging_current": st_chg,
        "number.inverter_battery_max_discharging_current": st_dis,
        "select.inverter_work_mode": st_mode,
    }

    async def fake_call(domain, service, data, blocking=True):
        eid = data["entity_id"]
        if domain == "select" and service == "select_option":
            states[eid].state = data["option"]
        elif domain == "number" and service == "set_value":
            states[eid].state = str(data["value"])

    hass.services.async_call = AsyncMock(side_effect=fake_call)
    hass.states.get = MagicMock(side_effect=lambda e: states.get(e))

    config = {
        CONF_DEYE_SELECT_WORK_MODE: "select.inverter_work_mode",
        CONF_DEYE_SWITCH_GRID_CHARGE: "select.inverter_program_1_charging",
        CONF_DEYE_NUMBER_CHARGE_CURRENT: "number.inverter_battery_grid_charging_current",
        CONF_DEYE_NUMBER_DISCHARGE_CURRENT: "number.inverter_battery_max_discharging_current",
        CONF_DEYE_HOLD_MODE: DEYE_HOLD_MODE_TOU_SOC,
        CONF_DEYE_NUMBER_TOU_SOC: "number.inverter_program_1_soc",
        CONF_DEYE_BATTERY_NOMINAL_VOLTAGE: 51.2,
        CONF_BASE_MIN_SOC: 0.20,
    }
    inv = DeyeInverter(hass, config)

    with patch("custom_components.smart_storage_ems.inverters.deye.asyncio.sleep", new_callable=AsyncMock):
        # 1. Force charge -> select 'grid' + ToU SOC 100%
        asyncio.run(inv.async_charge_battery(3500))
        assert st_select.state == "grid"
        assert float(st_tou.state) == 100.0

        # 2. Idempotency: calling force charge again with same power must NOT write again
        writes_before = inv.write_count
        asyncio.run(inv.async_charge_battery(3500))
        assert inv.write_count == writes_before

        # 3. HOLD (EPS-safe ToU SOC) -> select 'disabled' + ToU SOC stays 100%
        asyncio.run(inv.async_hold_battery())
        assert st_select.state == "disabled"
        assert float(st_tou.state) == 100.0

        # 4. Self-consumption -> keeps 'disabled' + restores ToU SOC to 20%
        asyncio.run(inv.async_self_consumption())
        assert st_select.state == "disabled"
        assert float(st_tou.state) == 20.0

        # 5. Off-Grid safety while charging -> forces 'disabled'
        st_select.state = "grid"
        asyncio.run(inv.async_on_offgrid())
        assert st_select.state == "disabled"


def test_deye_grid_charge_select_case_insensitive_and_invalid_guard():
    """Verify case-insensitive matching ('Grid'/'Disabled') and refusal on unrelated select."""
    from unittest.mock import patch

    hass = MagicMock()
    st_cap = MagicMock()
    st_cap.state = "Disabled"
    st_cap.attributes = {"options": ["Disabled", "Grid", "Generator", "Both"]}

    st_bad = MagicMock()
    st_bad.state = "Alpha"
    st_bad.attributes = {"options": ["Alpha", "Beta"]}

    async def fake_call(domain, service, data, blocking=True):
        if data["entity_id"] == "select.deye_p1":
            st_cap.state = data["option"]

    hass.services.async_call = AsyncMock(side_effect=fake_call)
    hass.states.get = MagicMock(
        side_effect=lambda e: st_cap if e == "select.deye_p1" else (st_bad if e == "select.wrong" else None)
    )

    with patch("custom_components.smart_storage_ems.inverters.deye.asyncio.sleep", new_callable=AsyncMock):
        inv_ok = DeyeInverter(hass, {CONF_DEYE_SWITCH_GRID_CHARGE: "select.deye_p1"})
        assert asyncio.run(inv_ok._async_set_grid_charge(True)) is True
        assert st_cap.state == "Grid"
        assert asyncio.run(inv_ok._async_set_grid_charge(False)) is True
        assert st_cap.state == "Disabled"

        # Invalid select entity: must refuse write cleanly (0 writes)
        inv_bad = DeyeInverter(hass, {CONF_DEYE_SWITCH_GRID_CHARGE: "select.wrong"})
        assert asyncio.run(inv_bad._async_set_grid_charge(True)) is False
        assert asyncio.run(inv_bad._async_set_grid_charge(False)) is False
        assert inv_bad.write_count == 0


def test_deye_grid_charge_select_contract_accepts_select_and_switch():
    """EntityContract for deye_switch_grid_charge must accept both switch.* and select.*."""
    from custom_components.smart_storage_ems.contracts import CONTRACT_REGISTRY

    contract = next(c for c in CONTRACT_REGISTRY if c.conf_key == CONF_DEYE_SWITCH_GRID_CHARGE)
    assert "switch" in contract.expected_ha_domains
    assert "select" in contract.expected_ha_domains

    hass = MagicMock()
    st = MagicMock()
    st.state = "disabled"
    st.attributes = {"options": ["disabled", "grid", "generator", "both"]}
    st.last_updated = None
    hass.states.get = MagicMock(return_value=st)
    _, res = contract.validate(hass, {CONF_DEYE_SWITCH_GRID_CHARGE: "select.inverter_program_1_charging"})
    assert res.status == "OK", f"Expected OK, got {res}"

"""Tests for Hoymiles HIT Inverter driver."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

from custom_components.smart_storage_ems.const import (
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
    CONF_HOYMILES_RATED_POWER,
    CONF_HOYMILES_SELECT_EMS_MODE,
    INVERTER_TYPE_HOYMILES,
)
from custom_components.smart_storage_ems.inverters import get_inverter_driver
from custom_components.smart_storage_ems.inverters.hoymiles import HoymilesInverter


def test_hoymiles_power_to_percent():
    """Test power in Watts to percent calculation."""
    hass = MagicMock()
    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)
    assert driver._power_to_percent(5000) == 50.0
    assert driver._power_to_percent(2500) == 25.0
    assert driver._power_to_percent(10000) == 100.0
    assert driver._power_to_percent(12000) == 100.0
    assert driver._power_to_percent(0) == 0.0


def test_hoymiles_hold_battery():
    """Test putting Hoymiles into standby (0% power, self-use)."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    # Mock states
    ems_mode_state = MagicMock(state="Ładowanie z sieci", attributes={"options": ["Autokonsumpcja (Self-Use)", "Ładowanie z sieci"]})
    charge_pow_state = MagicMock(state="50.0")
    disch_pow_state = MagicMock(state="50.0")

    def mock_get(entity_id):
        if entity_id == "select.hoymiles_ems_mode":
            return ems_mode_state
        if entity_id == "number.hoymiles_charge_pow":
            return charge_pow_state
        if entity_id == "number.hoymiles_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.hoymiles_ems_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.hoymiles_charge_pow",
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.hoymiles_disch_pow",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = get_inverter_driver(hass, config)
    assert isinstance(driver, HoymilesInverter)

    asyncio.run(driver.async_hold_battery())

    # Verify calls to set 0% power and switch to Self-Use
    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 0.0 and data.get("entity_id") == "number.hoymiles_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 0.0 and data.get("entity_id") == "number.hoymiles_disch_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Autokonsumpcja (Self-Use)"
        for d, s, data in domains_and_services
    )


def test_hoymiles_self_consumption():
    """Test switching Hoymiles back to normal self-consumption."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    ems_mode_state = MagicMock(state="Ładowanie z sieci", attributes={"options": ["Autokonsumpcja (Self-Use)", "Ładowanie z sieci"]})
    charge_pow_state = MagicMock(state="0.0")
    disch_pow_state = MagicMock(state="0.0")

    def mock_get(entity_id):
        if entity_id == "select.hoymiles_ems_mode":
            return ems_mode_state
        if entity_id == "number.hoymiles_charge_pow":
            return charge_pow_state
        if entity_id == "number.hoymiles_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.hoymiles_ems_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.hoymiles_charge_pow",
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.hoymiles_disch_pow",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)
    asyncio.run(driver.async_self_consumption())

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 100.0 and data.get("entity_id") == "number.hoymiles_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 100.0 and data.get("entity_id") == "number.hoymiles_disch_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Autokonsumpcja (Self-Use)"
        for d, s, data in domains_and_services
    )


def test_hoymiles_force_charge():
    """Test force charging battery with target power."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    ems_mode_state = MagicMock(state="Autokonsumpcja (Self-Use)", attributes={"options": ["Autokonsumpcja (Self-Use)", "Ładowanie z sieci"]})
    charge_pow_state = MagicMock(state="0.0")
    charge_soc_state = MagicMock(state="80.0")

    def mock_get(entity_id):
        if entity_id == "select.hoymiles_ems_mode":
            return ems_mode_state
        if entity_id == "number.hoymiles_charge_pow":
            return charge_pow_state
        if entity_id == "number.hoymiles_charge_soc":
            return charge_soc_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.hoymiles_ems_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.hoymiles_charge_pow",
        CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC: "number.hoymiles_charge_soc",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)
    # Charge with 4000 W -> 40.0%
    asyncio.run(driver.async_charge_battery(4000))

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 40.0 and data.get("entity_id") == "number.hoymiles_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 100.0 and data.get("entity_id") == "number.hoymiles_charge_soc"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Ładowanie z sieci"
        for d, s, data in domains_and_services
    )


def test_hoymiles_charge_keeps_user_discharge_limit():
    """Charge must not touch a user-set (non-frozen) discharge limit, but restore a 0% one."""
    for cur, expect_write in (("40.0", False), ("0.0", True)):
        hass = MagicMock()
        hass.services.async_call = AsyncMock()
        states = {"number.dis": MagicMock(state=cur)}
        hass.states.get = lambda e: states.get(e)
        config = {
            "inverter_type": INVERTER_TYPE_HOYMILES,
            CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.dis",
            CONF_HOYMILES_RATED_POWER: 10000,
        }
        driver = HoymilesInverter(hass, config)
        asyncio.run(driver.async_charge_battery(4000))
        wrote = any(c[0][2].get("entity_id") == "number.dis" for c in hass.services.async_call.call_args_list)
        assert wrote is expect_write


def test_hoymiles_offgrid_restores_remembered_discharge_limit():
    """HOLD remembers discharge limit; off-grid restores it (100% fallback)."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    disch = MagicMock(state="60.0")
    hass.states.get = lambda e: disch if e == "number.hoymiles_disch_pow" else None
    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.hoymiles_disch_pow",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)
    asyncio.run(driver.async_hold_battery())
    assert driver._last_discharge_power_pct == 60.0
    disch.state = "0.0"
    hass.services.async_call.reset_mock()
    asyncio.run(driver.async_on_offgrid())
    hass.services.async_call.assert_any_call(
        "number", "set_value",
        {"entity_id": "number.hoymiles_disch_pow", "value": 60.0},
        blocking=True,
    )
    # Fallback 100% when nothing remembered
    driver2 = HoymilesInverter(hass, config)
    hass.services.async_call.reset_mock()
    asyncio.run(driver2.async_on_offgrid())
    hass.services.async_call.assert_any_call(
        "number", "set_value",
        {"entity_id": "number.hoymiles_disch_pow", "value": 100.0},
        blocking=True,
    )


def test_hoymiles_cloud_modes_and_step_quantization():
    """Hoymiles Cloud options ('Force Charge Mode', 'Force Discharge Mode') + step=1 + None min_soc."""
    cloud_options = [
        "Self-Consumption Mode",
        "Economy Mode",
        "Backup Mode",
        "Off-Grid Mode",
        "Force Charge Mode",
        "Force Discharge Mode",
        "Peak Shaving Mode",
        "Time of Use Mode",
    ]
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    states = {
        "select.batt_mode": MagicMock(state="Self-Consumption Mode", attributes={"options": cloud_options}),
        "number.fc_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1, "unit_of_measurement": "%"}),
        "number.fd_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1, "unit_of_measurement": "%"}),
        "number.fc_soc": MagicMock(state="70", attributes={"min": 0, "max": 100, "step": 1, "unit_of_measurement": "%"}),
        "number.fd_soc": MagicMock(state="30", attributes={"min": 0, "max": 100, "step": 1, "unit_of_measurement": "%"}),
        "number.self_soc": MagicMock(state="30", attributes={"min": 0, "max": 100, "step": 1, "unit_of_measurement": "%"}),
    }
    hass.states.get = lambda e: states.get(e)
    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.batt_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.fc_pow",
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.fd_pow",
        CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC: "number.fc_soc",
        CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC: "number.fd_soc",
        CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC: "number.self_soc",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)

    # 3540 W -> 35.4% -> quantized to 35.0 for step=1
    asyncio.run(driver.async_charge_battery(3540))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.fc_soc", "value": 100.0}) in calls
    assert ("number", "set_value", {"entity_id": "number.fc_pow", "value": 35.0}) in calls
    assert ("select", "select_option", {"entity_id": "select.batt_mode", "option": "Force Charge Mode"}) in calls
    # Must NOT touch force discharge power in Reserve-SoC mode
    assert not any(d == "number" and data.get("entity_id") == "number.fd_pow" for d, _, data in calls)

    # Export with dynamic_min_soc_pct=None must NOT crash with TypeError and must default to 20.0
    hass.services.async_call.reset_mock()
    states["select.batt_mode"].state = "Self-Consumption Mode"
    asyncio.run(driver.async_export_to_grid(4260))  # 42.6% -> 43.0
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.fd_soc", "value": 20.0}) in calls
    assert ("number", "set_value", {"entity_id": "number.fd_pow", "value": 43.0}) in calls
    assert ("select", "select_option", {"entity_id": "select.batt_mode", "option": "Force Discharge Mode"}) in calls


def test_hoymiles_cloud_reserve_soc_hold_and_restore():
    """Reserve-SoC HOLD raises Self-Consumption Reserve SoC to 100%, preserves Force sliders, and restores cleanly."""
    cloud_options = ["Self-Consumption Mode", "Force Charge Mode", "Force Discharge Mode"]
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    states = {
        "select.batt_mode": MagicMock(state="Force Charge Mode", attributes={"options": cloud_options}),
        "number.fc_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1}),
        "number.fd_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1}),
        "number.self_soc": MagicMock(state="30", attributes={"min": 0, "max": 100, "step": 1}),
    }
    hass.states.get = lambda e: states.get(e)
    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.batt_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.fc_pow",
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.fd_pow",
        CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC: "number.self_soc",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)

    asyncio.run(driver.async_hold_battery())
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.self_soc", "value": 100.0}) in calls
    assert ("select", "select_option", {"entity_id": "select.batt_mode", "option": "Self-Consumption Mode"}) in calls
    # Force Charge/Discharge power sliders must NOT be zeroed
    assert not any(data.get("entity_id") in ("number.fc_pow", "number.fd_pow") for _, _, data in calls)

    # Simulate HA state updated to HOLD
    states["select.batt_mode"].state = "Self-Consumption Mode"
    states["number.self_soc"].state = "100"
    assert driver.is_in_self_consumption() is False

    # Unavailable reserve SoC must also return False
    states["number.self_soc"].state = "unavailable"
    assert driver.is_in_self_consumption() is False

    # Restore via async_self_consumption with dynamic_min_soc_pct
    states["number.self_soc"].state = "100"
    driver.set_dynamic_min_soc(0.25)
    hass.services.async_call.reset_mock()
    asyncio.run(driver.async_self_consumption())
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.self_soc", "value": 25.0}) in calls
    assert not any(data.get("entity_id") in ("number.fc_pow", "number.fd_pow") for _, _, data in calls)

    states["number.self_soc"].state = "25"
    assert driver.is_in_self_consumption() is True

    # Off-grid failsafe restores reserve SoC from 100%
    states["number.self_soc"].state = "100"
    hass.services.async_call.reset_mock()
    asyncio.run(driver.async_on_offgrid())
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.self_soc", "value": 25.0}) in calls


def test_hoymiles_esphome_watt_unit_and_clamp():
    """ESPHome Modbus entities in Watts (unit_of_measurement='W') receive clamped Watts, not percent."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    states = {
        "select.esp_mode": MagicMock(state="General", attributes={"options": ["General", "Force Charge", "Force Discharge"]}),
        "number.esp_chg_w": MagicMock(state="0", attributes={"min": 0, "max": 8000, "step": 100, "unit_of_measurement": "W"}),
        "number.esp_dis_w": MagicMock(state="0", attributes={"min": 0, "max": 8000, "step": 100, "unit_of_measurement": "W"}),
    }
    hass.states.get = lambda e: states.get(e)
    config = {
        "inverter_type": INVERTER_TYPE_HOYMILES,
        CONF_HOYMILES_SELECT_EMS_MODE: "select.esp_mode",
        CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.esp_chg_w",
        CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.esp_dis_w",
        CONF_HOYMILES_RATED_POWER: 10000,
    }
    driver = HoymilesInverter(hass, config)

    # 4540 W -> quantized to 4500.0 W (step=100), unfreezes discharge to max=8000.0 W
    asyncio.run(driver.async_charge_battery(4540))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.esp_chg_w", "value": 4500.0}) in calls
    assert ("number", "set_value", {"entity_id": "number.esp_dis_w", "value": 8000.0}) in calls
    assert ("select", "select_option", {"entity_id": "select.esp_mode", "option": "Force Charge"}) in calls

    # Self-consumption restores full max=8000.0 W
    hass.services.async_call.reset_mock()
    states["esp_mode"] = states["select.esp_mode"]
    states["select.esp_mode"].state = "Force Charge"
    states["number.esp_chg_w"].state = "4500"
    states["number.esp_dis_w"].state = "0"
    asyncio.run(driver.async_self_consumption())
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.esp_chg_w", "value": 8000.0}) in calls
    assert ("number", "set_value", {"entity_id": "number.esp_dis_w", "value": 8000.0}) in calls
    assert ("select", "select_option", {"entity_id": "select.esp_mode", "option": "General"}) in calls


def test_hoymiles_unmatched_select_option_no_invalid_write():
    """Never send an invalid option when entity reports non-empty options with no alias match."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    states = {
        "select.weird": MagicMock(state="Mode A", attributes={"options": ["Mode A", "Mode B"]}),
    }
    hass.states.get = lambda e: states.get(e)
    driver = HoymilesInverter(hass, {CONF_HOYMILES_SELECT_EMS_MODE: "select.weird"})
    asyncio.run(driver.async_charge_battery(3000))
    assert hass.services.async_call.call_count == 0


def test_hoymiles_observer_mode_zero_writes():
    """Observer-only mode blocks every write in HoymilesInverter."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    states = {
        "select.batt_mode": MagicMock(state="Self-Consumption Mode", attributes={"options": ["Self-Consumption Mode", "Force Charge Mode", "Force Discharge Mode"]}),
        "number.fc_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1}),
        "number.fd_pow": MagicMock(state="50.0", attributes={"min": 0, "max": 100, "step": 1}),
        "number.self_soc": MagicMock(state="30", attributes={"min": 0, "max": 100, "step": 1}),
    }
    hass.states.get = lambda e: states.get(e)
    driver = HoymilesInverter(
        hass,
        {
            CONF_HOYMILES_SELECT_EMS_MODE: "select.batt_mode",
            CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER: "number.fc_pow",
            CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER: "number.fd_pow",
            CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC: "number.self_soc",
        },
    )
    driver.set_observer_only_mode(True)
    asyncio.run(driver.async_hold_battery())
    asyncio.run(driver.async_self_consumption())
    asyncio.run(driver.async_charge_battery(4000))
    asyncio.run(driver.async_export_to_grid(4000))
    asyncio.run(driver.async_on_offgrid())
    assert hass.services.async_call.call_count == 0
    assert driver.write_count == 0

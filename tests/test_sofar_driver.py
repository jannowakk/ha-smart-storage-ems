"""Tests for Sofar Solar HYD Inverter driver."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

from custom_components.smart_storage_ems.const import (
    CONF_SOFAR_NUMBER_CHARGE_POWER,
    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
    CONF_SOFAR_SELECT_WORK_MODE,
    INVERTER_TYPE_SOFAR,
)
from custom_components.smart_storage_ems.inverters import get_inverter_driver
from custom_components.smart_storage_ems.inverters.sofar import SofarInverter


def test_sofar_hold_battery():
    """Test putting Sofar HYD into standby (0 W discharge, passive/hold)."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    work_mode_state = MagicMock(state="Self-use", attributes={"options": ["Self-use", "Passive Mode", "Time-of-use"]})
    charge_pow_state = MagicMock(state="1000.0")
    disch_pow_state = MagicMock(state="2000.0")

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return work_mode_state
        if entity_id == "number.sofar_charge_pow":
            return charge_pow_state
        if entity_id == "number.sofar_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_charge_pow",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_disch_pow",
    }
    driver = get_inverter_driver(hass, config)
    assert isinstance(driver, SofarInverter)

    asyncio.run(driver.async_hold_battery())

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 0.0 and data.get("entity_id") == "number.sofar_disch_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 0.0 and data.get("entity_id") == "number.sofar_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Passive Mode"
        for d, s, data in domains_and_services
    )


def test_sofar_self_consumption():
    """Test switching Sofar HYD back to normal self-consumption."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    work_mode_state = MagicMock(state="Passive Mode", attributes={"options": ["Self-use", "Passive Mode"]})
    charge_pow_state = MagicMock(state="2500.0")
    disch_pow_state = MagicMock(state="0.0")

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return work_mode_state
        if entity_id == "number.sofar_charge_pow":
            return charge_pow_state
        if entity_id == "number.sofar_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_charge_pow",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_disch_pow",
    }
    driver = SofarInverter(hass, config)
    asyncio.run(driver.async_self_consumption())

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 0.0 and data.get("entity_id") == "number.sofar_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Self-use"
        for d, s, data in domains_and_services
    )


def test_sofar_force_charge():
    """Test force charging Sofar HYD at specified power in Watts."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    work_mode_state = MagicMock(state="Self-use", attributes={"options": ["Self-use", "Passive Mode"]})
    charge_pow_state = MagicMock(state="0.0")
    disch_pow_state = MagicMock(state="0.0")

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return work_mode_state
        if entity_id == "number.sofar_charge_pow":
            return charge_pow_state
        if entity_id == "number.sofar_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_charge_pow",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_disch_pow",
    }
    driver = SofarInverter(hass, config)
    asyncio.run(driver.async_charge_battery(3000))

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 3000.0 and data.get("entity_id") == "number.sofar_charge_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Passive Mode"
        for d, s, data in domains_and_services
    )


def test_sofar_force_export():
    """Test force discharging Sofar HYD to grid at specified power in Watts."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    work_mode_state = MagicMock(state="Self-use", attributes={"options": ["Self-use", "Passive Mode"]})
    charge_pow_state = MagicMock(state="0.0")
    disch_pow_state = MagicMock(state="0.0")

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return work_mode_state
        if entity_id == "number.sofar_charge_pow":
            return charge_pow_state
        if entity_id == "number.sofar_disch_pow":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_charge_pow",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_disch_pow",
    }
    driver = SofarInverter(hass, config)
    asyncio.run(driver.async_export_to_grid(2500))

    calls = hass.services.async_call.call_args_list
    domains_and_services = [(c[0][0], c[0][1], c[0][2]) for c in calls]
    assert any(
        d == "number" and s == "set_value" and data.get("value") == 2500.0 and data.get("entity_id") == "number.sofar_disch_pow"
        for d, s, data in domains_and_services
    )
    assert any(
        d == "select" and s == "select_option" and data.get("option") == "Passive Mode"
        for d, s, data in domains_and_services
    )


def test_sofar_optional_power_entities_no_safety_halt():
    """Sofar charge/discharge power number entities must be optional (no Safety Halt when omitted)."""
    from custom_components.smart_storage_ems.contracts import get_critical_configuration_errors

    hass = MagicMock()
    work_mode_state = MagicMock(
        state="Self-use",
        attributes={"options": ["Self-use", "Passive Mode", "Time-of-use"]},
    )

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return work_mode_state
        return None

    hass.states.get = mock_get

    # 1) Work mode configured, both power number entities omitted -> NO Sofar errors
    config_ok = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
    }
    errors = get_critical_configuration_errors(hass, config_ok)
    sofar_errors = [
        e for e in errors
        if e["conf_key"] in (
            CONF_SOFAR_SELECT_WORK_MODE,
            CONF_SOFAR_NUMBER_CHARGE_POWER,
            CONF_SOFAR_NUMBER_DISCHARGE_POWER,
        )
    ]
    assert sofar_errors == [], f"Expected no Sofar critical errors when power fields omitted, got: {sofar_errors}"

    # 2) Work mode missing -> MUST still trigger NOT_CONFIGURED
    config_missing_mode = {
        "inverter_type": INVERTER_TYPE_SOFAR,
    }
    errors_missing = get_critical_configuration_errors(hass, config_missing_mode)
    assert any(
        e["conf_key"] == CONF_SOFAR_SELECT_WORK_MODE and e["status"] == "NOT_CONFIGURED"
        for e in errors_missing
    ), f"Expected NOT_CONFIGURED for missing work mode, got: {errors_missing}"


def test_sofar_driver_without_power_entities():
    """Sofar driver must work cleanly using only select_work_mode when power entities are None."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_holder = {"mode": "Self-use"}

    def mock_get(entity_id):
        if entity_id == "select.sofar_work_mode":
            return MagicMock(
                state=state_holder["mode"],
                attributes={"options": ["Self-use", "Passive Mode", "Time-of-use"]},
            )
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_work_mode",
    }
    driver = SofarInverter(hass, config)

    asyncio.run(driver.async_hold_battery())
    state_holder["mode"] = "Passive Mode"
    asyncio.run(driver.async_self_consumption())
    state_holder["mode"] = "Self-use"
    asyncio.run(driver.async_charge_battery(3000))
    state_holder["mode"] = "Self-use"
    asyncio.run(driver.async_export_to_grid(2500))

    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert not any(d == "number" for d, _, _ in calls), f"Unexpected number service call: {calls}"
    select_opts = [data.get("option") for d, s, data in calls if d == "select" and s == "select_option"]
    assert select_opts == ["Passive Mode", "Self-use", "Passive Mode", "Passive Mode"], f"Got: {select_opts}"

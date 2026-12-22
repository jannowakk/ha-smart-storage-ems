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


def test_sofar_commit_button_pressed_only_on_change():
    """Sofar commit button (solax_modbus) is pressed after passive writes and skipped when steady."""
    from custom_components.smart_storage_ems.const import CONF_SOFAR_BUTTON_COMMIT

    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state = {"mode": "Self-use", "chg": "0.0", "dis": "0.0"}

    def mock_get(entity_id):
        if entity_id == "select.sofar_energy_storage_mode":
            return MagicMock(state=state["mode"], attributes={"options": ["Self-use", "Passive Mode"]})
        if entity_id == "number.sofar_passive_maximum_battery_power":
            return MagicMock(state=state["chg"])
        if entity_id == "number.sofar_passive_minimum_battery_power":
            return MagicMock(state=state["dis"])
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_energy_storage_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_passive_maximum_battery_power",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_passive_minimum_battery_power",
        CONF_SOFAR_BUTTON_COMMIT: "button.sofar_passive_update_battery_charge_discharge",
    }
    driver = SofarInverter(hass, config)

    # First charge call: mode + charge power change -> commit button must be pressed once
    asyncio.run(driver.async_charge_battery(3000))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert calls[-1] == (
        "button",
        "press",
        {"entity_id": "button.sofar_passive_update_battery_charge_discharge"},
    ), f"Expected commit button press as final call, got: {calls}"

    # Steady state within deadband -> no commit button press
    hass.services.async_call.reset_mock()
    state["mode"] = "Passive Mode"
    state["chg"] = "3000.0"
    state["dis"] = "0.0"
    asyncio.run(driver.async_charge_battery(3010))
    assert hass.services.async_call.call_count == 0, "Should not press commit button when nothing changed"


def test_sofar_force_export_negative_min_attribute():
    """Sofar G3 passive_minimum_battery_power (min < 0) receives negative Watts on export."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    work_mode_state = MagicMock(state="Self-use", attributes={"options": ["Self-use", "Passive Mode"]})
    charge_pow_state = MagicMock(state="2500.0", attributes={"min": 0, "max": 20000})
    disch_pow_state = MagicMock(state="0.0", attributes={"min": -20000, "max": 0})

    def mock_get(entity_id):
        if entity_id == "select.sofar_energy_storage_mode":
            return work_mode_state
        if entity_id == "number.sofar_passive_maximum_battery_power":
            return charge_pow_state
        if entity_id == "number.sofar_passive_minimum_battery_power":
            return disch_pow_state
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_energy_storage_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_passive_maximum_battery_power",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_passive_minimum_battery_power",
    }
    driver = SofarInverter(hass, config)
    asyncio.run(driver.async_export_to_grid(2500))

    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert (
        "number",
        "set_value",
        {"entity_id": "number.sofar_passive_maximum_battery_power", "value": 0.0},
    ) in calls
    assert (
        "number",
        "set_value",
        {"entity_id": "number.sofar_passive_minimum_battery_power", "value": -2500.0},
    ) in calls, f"Expected negative discharge value -2500.0, got: {calls}"


def test_invert_grid_import_sign():
    """Coordinator _apply_grid_import_sign normalizes negative-import sensors (e.g. Sofar PCC)."""
    from custom_components.smart_storage_ems.const import CONF_INVERT_GRID_IMPORT
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

    coord = SmartStorageCoordinator.__new__(SmartStorageCoordinator)
    coord.config = {CONF_INVERT_GRID_IMPORT: True}
    assert coord._apply_grid_import_sign(-4760.0) == 4760.0
    assert coord._apply_grid_import_sign(1200.0) == -1200.0
    assert coord._apply_grid_import_sign(0.0) == 0.0
    assert coord._apply_grid_import_sign(None) is None

    coord.config = {CONF_INVERT_GRID_IMPORT: False}
    assert coord._apply_grid_import_sign(-4760.0) == -4760.0
    assert coord._apply_grid_import_sign(1200.0) == 1200.0


def test_sofar_g3_bidirectional_window_charge_export_hold():
    """Sofar G3 solax_modbus [-P, +P] window sets [P, P] for charge, [-P, -P] for export, [0, 0] for hold in safe min<=max order."""
    from custom_components.smart_storage_ems.const import CONF_SOFAR_BUTTON_COMMIT

    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state = {"mode": "Self Use", "max_p": "0.0", "min_p": "0.0"}

    def mock_get(entity_id):
        if entity_id == "select.sofar_energy_storage_mode":
            return MagicMock(state=state["mode"], attributes={"options": ["Self Use", "Time of Use", "Passive Mode"]})
        if entity_id == "number.sofar_passive_maximum_battery_power":
            return MagicMock(state=state["max_p"], attributes={"min": -20000, "max": 20000})
        if entity_id == "number.sofar_passive_minimum_battery_power":
            return MagicMock(state=state["min_p"], attributes={"min": -20000, "max": 20000})
        return None

    hass.states.get = mock_get

    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_energy_storage_mode",
        CONF_SOFAR_NUMBER_CHARGE_POWER: "number.sofar_passive_maximum_battery_power",
        CONF_SOFAR_NUMBER_DISCHARGE_POWER: "number.sofar_passive_minimum_battery_power",
        CONF_SOFAR_BUTTON_COMMIT: "button.sofar_passive_update_battery_charge_discharge",
    }
    driver = SofarInverter(hass, config)

    # 1) Force charge 2500 W -> must raise max first, then min = +2500 W, then commit
    asyncio.run(driver.async_charge_battery(2500))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert calls == [
        ("select", "select_option", {"entity_id": "select.sofar_energy_storage_mode", "option": "Passive Mode"}),
        ("number", "set_value", {"entity_id": "number.sofar_passive_maximum_battery_power", "value": 2500.0}),
        ("number", "set_value", {"entity_id": "number.sofar_passive_minimum_battery_power", "value": 2500.0}),
        ("button", "press", {"entity_id": "button.sofar_passive_update_battery_charge_discharge"}),
    ], f"Unexpected charge calls: {calls}"

    # 2) Hold from (+2500, +2500) -> must lower min to 0 first, then max to 0, then commit
    hass.services.async_call.reset_mock()
    state["mode"] = "Passive Mode"
    state["max_p"] = "2500.0"
    state["min_p"] = "2500.0"
    asyncio.run(driver.async_hold_battery())
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert calls == [
        ("number", "set_value", {"entity_id": "number.sofar_passive_minimum_battery_power", "value": 0.0}),
        ("number", "set_value", {"entity_id": "number.sofar_passive_maximum_battery_power", "value": 0.0}),
        ("button", "press", {"entity_id": "button.sofar_passive_update_battery_charge_discharge"}),
    ], f"Unexpected hold calls: {calls}"

    # 3) Force export 3000 W -> must lower min to -3000 first, then max to -3000, then commit
    hass.services.async_call.reset_mock()
    state["max_p"] = "0.0"
    state["min_p"] = "0.0"
    asyncio.run(driver.async_export_to_grid(3000))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert calls == [
        ("number", "set_value", {"entity_id": "number.sofar_passive_minimum_battery_power", "value": -3000.0}),
        ("number", "set_value", {"entity_id": "number.sofar_passive_maximum_battery_power", "value": -3000.0}),
        ("button", "press", {"entity_id": "button.sofar_passive_update_battery_charge_discharge"}),
    ], f"Unexpected export calls: {calls}"

    # 4) Clamping to entity bounds (25000 W clamped to max 20000 W)
    hass.services.async_call.reset_mock()
    state["max_p"] = "0.0"
    state["min_p"] = "0.0"
    asyncio.run(driver.async_charge_battery(25000))
    calls = [(c[0][0], c[0][1], c[0][2]) for c in hass.services.async_call.call_args_list]
    assert ("number", "set_value", {"entity_id": "number.sofar_passive_maximum_battery_power", "value": 20000.0}) in calls
    assert ("number", "set_value", {"entity_id": "number.sofar_passive_minimum_battery_power", "value": 20000.0}) in calls


def test_sofar_standby_prevention_and_button_contract():
    """Verify Passive Mode keepalive button press + observer gate + button 'unknown' state contract OK."""
    from custom_components.smart_storage_ems.const import CONF_SOFAR_BUTTON_COMMIT
    from custom_components.smart_storage_ems.contracts import validate_all_entities

    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    mode_state = {"val": "Passive Mode"}

    def mock_get(entity_id):
        if entity_id == "select.sofar_energy_storage_mode":
            return MagicMock(state=mode_state["val"], attributes={"options": ["Self Use", "Passive Mode"]})
        if entity_id == "button.sofar_passive_update":
            return MagicMock(state="unknown", attributes={})
        return None

    hass.states.get = mock_get
    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_energy_storage_mode",
        CONF_SOFAR_BUTTON_COMMIT: "button.sofar_passive_update",
    }
    driver = SofarInverter(hass, config)

    # 1) Standby prevention must NOT spam button.press in a periodic loop (EEPROM protection)
    asyncio.run(driver.async_apply_standby_prevention())
    assert hass.services.async_call.call_count == 0
    assert driver.write_count == 0

    # 2) Guard against misconfigured *timeout* button (e.g. passive_update_timeout writes EEPROM)
    timeout_cfg = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_energy_storage_mode",
        CONF_SOFAR_BUTTON_COMMIT: "button.sofar_passive_update_timeout",
    }
    timeout_driver = SofarInverter(hass, timeout_cfg)
    mode_state["val"] = "Self Use"
    asyncio.run(timeout_driver.async_hold_battery())
    assert not any(
        c[0][0] == "button" for c in hass.services.async_call.call_args_list
    ), "Sofar driver must refuse to press *timeout* config button"

    # 3) Contract validation: button in state "unknown" must be OK (not WARNING)
    health = validate_all_entities(hass, config)
    btn_res = health.get("button.sofar_passive_update")
    assert btn_res is not None and btn_res["status"] == "OK", f"Expected OK for unknown button, got: {btn_res}"


def test_sofar_passive_timeout_diagnostic_warning():
    """Diagnostic contracts warn when Sofar G3 select.*_passive_timeout != Disabled without blocking control."""
    from custom_components.smart_storage_ems.contracts import (
        get_critical_configuration_errors,
        validate_all_entities,
    )

    timeout_state = {"val": "5 Hours"}
    hass = MagicMock()

    def mock_get(entity_id):
        if entity_id == "select.sofar_inverter_foto_energy_storage_mode":
            return MagicMock(state="Passive Mode", attributes={"options": ["Self Use", "Passive Mode"]}, last_updated=None)
        if entity_id == "select.sofar_inverter_foto_passive_timeout":
            if timeout_state["val"] is None:
                return None
            return MagicMock(state=timeout_state["val"], attributes={"options": ["Disabled", "5 Hours"]}, last_updated=None)
        return None

    hass.states.get = mock_get
    config = {
        "inverter_type": INVERTER_TYPE_SOFAR,
        CONF_SOFAR_SELECT_WORK_MODE: "select.sofar_inverter_foto_energy_storage_mode",
    }

    # 1) Non-Disabled timeout -> WARNING in diagnostics, never a critical Safety Halt error
    health = validate_all_entities(hass, config)
    t_res = health.get("select.sofar_inverter_foto_passive_timeout")
    assert t_res is not None and t_res["status"] == "WARNING", f"Expected WARNING, got: {t_res}"
    assert "5 Hours" in (t_res["issue"] or "") and "Disabled" in (t_res["issue"] or "")
    crit = get_critical_configuration_errors(hass, config)
    assert not any(e.get("entity_id") == "select.sofar_inverter_foto_passive_timeout" for e in crit)

    # 2) Disabled timeout -> OK
    timeout_state["val"] = "Disabled"
    health_ok = validate_all_entities(hass, config)
    t_ok = health_ok.get("select.sofar_inverter_foto_passive_timeout")
    assert t_ok is not None and t_ok["status"] == "OK" and t_ok["issue"] is None, f"Expected OK, got: {t_ok}"

    # 3) Missing entity (non-solax_modbus profile) -> not added
    timeout_state["val"] = None
    health_none = validate_all_entities(hass, config)
    assert "select.sofar_inverter_foto_passive_timeout" not in health_none

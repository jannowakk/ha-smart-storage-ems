"""Unit tests for SolaX Inverter HAL Driver (X1/X3 Hybrid Gen3/Gen4)."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

from custom_components.smart_storage_ems.const import (
    CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE,
    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
    CONF_SOLAX_SELECT_MANUAL_MODE,
    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
)
from custom_components.smart_storage_ems.inverters.solax import (
    BACK_UP_OPTIONS,
    FEED_IN_OPTIONS,
    FORCE_CHARGE_OPTIONS,
    MANUAL_OPTIONS,
    SELF_USE_OPTIONS,
    STOP_OPTIONS,
    SolaxInverter,
)


def test_solax_hold_battery():
    """Test holding battery engages Back Up Mode and stops manual charge/discharge."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use Mode"
    state_mode.attributes = {"options": ["Self Use Mode", "Feedin Priority", "Back Up Mode", "Manual Mode"]}

    state_manual = MagicMock()
    state_manual.state = "Force Charge"
    state_manual.attributes = {"options": ["Stop", "Force Charge", "Force Discharge"]}

    def get_state(entity_id):
        if entity_id == "select.solax_charger_use_mode":
            return state_mode
        if entity_id == "select.solax_manual_mode_select":
            return state_manual
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_SOLAX_SELECT_CHARGER_USE_MODE: "select.solax_charger_use_mode",
        CONF_SOLAX_SELECT_MANUAL_MODE: "select.solax_manual_mode_select",
    }
    inverter = SolaxInverter(hass, config)
    asyncio.run(inverter.async_hold_battery())

    # Check charger mode set to Back Up Mode
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_charger_use_mode", "option": "Back Up Mode"},
        blocking=True,
    )
    # Check manual mode set to Stop
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_manual_mode_select", "option": "Stop"},
        blocking=True,
    )


def test_solax_self_consumption():
    """Test restoring self consumption sets Self Use Mode and stops manual mode."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Back Up Mode"
    state_mode.attributes = {"options": ["Self Use Mode", "Feedin Priority", "Back Up Mode", "Manual Mode"]}

    state_manual = MagicMock()
    state_manual.state = "Stop"
    state_manual.attributes = {"options": ["Stop", "Force Charge", "Force Discharge"]}

    def get_state(entity_id):
        if entity_id == "select.solax_charger_use_mode":
            return state_mode
        if entity_id == "select.solax_manual_mode_select":
            return state_manual
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_SOLAX_SELECT_CHARGER_USE_MODE: "select.solax_charger_use_mode",
        CONF_SOLAX_SELECT_MANUAL_MODE: "select.solax_manual_mode_select",
    }
    inverter = SolaxInverter(hass, config)
    asyncio.run(inverter.async_self_consumption())

    # Check charger mode set to Self Use Mode
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_charger_use_mode", "option": "Self Use Mode"},
        blocking=True,
    )


def test_solax_force_charge():
    """Test force charging battery converts Watts to Amps, sets current and activates Manual Force Charge."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use Mode"
    state_mode.attributes = {"options": ["Self Use Mode", "Feedin Priority", "Back Up Mode", "Manual Mode"]}

    state_manual = MagicMock()
    state_manual.state = "Stop"
    state_manual.attributes = {"options": ["Stop", "Force Charge", "Force Discharge"]}

    state_current = MagicMock()
    state_current.state = "0.0"

    state_voltage = MagicMock()
    state_voltage.state = "200.0"

    def get_state(entity_id):
        if entity_id == "select.solax_charger_use_mode":
            return state_mode
        if entity_id == "select.solax_manual_mode_select":
            return state_manual
        if entity_id == "number.solax_battery_charge_max_current":
            return state_current
        if entity_id == "sensor.solax_battery_voltage":
            return state_voltage
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_SOLAX_SELECT_CHARGER_USE_MODE: "select.solax_charger_use_mode",
        CONF_SOLAX_SELECT_MANUAL_MODE: "select.solax_manual_mode_select",
        CONF_SOLAX_NUMBER_CHARGE_CURRENT: "number.solax_battery_charge_max_current",
        CONF_SOLAX_SENSOR_BATTERY_VOLTAGE: "sensor.solax_battery_voltage",
        CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE: 200.0,
    }
    inverter = SolaxInverter(hass, config)

    # Force charge at 3000 W -> 3000 W / 200 V = 15.0 A
    asyncio.run(inverter.async_charge_battery(3000))

    # Verify current set to 15.0 A
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.solax_battery_charge_max_current", "value": 15.0},
        blocking=True,
    )
    # Verify mode set to Manual Mode
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_charger_use_mode", "option": "Manual Mode"},
        blocking=True,
    )
    # Verify manual mode set to Force Charge
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_manual_mode_select", "option": "Force Charge"},
        blocking=True,
    )


def test_solax_force_export():
    """Test arbitrage export engages Feedin Priority mode."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use Mode"
    state_mode.attributes = {"options": ["Self Use Mode", "Feedin Priority", "Back Up Mode", "Manual Mode"]}

    def get_state(entity_id):
        if entity_id == "select.solax_charger_use_mode":
            return state_mode
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_SOLAX_SELECT_CHARGER_USE_MODE: "select.solax_charger_use_mode",
    }
    inverter = SolaxInverter(hass, config)
    asyncio.run(inverter.async_export_to_grid(4000))

    # Verify charger mode set to Feedin Priority
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.solax_charger_use_mode", "option": "Feedin Priority"},
        blocking=True,
    )

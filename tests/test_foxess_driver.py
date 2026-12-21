"""Unit tests for FoxESS Inverter HAL Driver (H1, H3, AIO, KH)."""

import asyncio
import math
from types import MappingProxyType
from unittest.mock import AsyncMock, MagicMock

from custom_components.smart_storage_ems.const import (
    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
    CONF_FOXESS_SELECT_WORK_MODE,
)
from custom_components.smart_storage_ems.inverters.foxess import (
    BACK_UP_OPTIONS,
    FEED_IN_OPTIONS,
    FoxessInverter,
    SELF_USE_OPTIONS,
    detect_power_unit,
    get_number_bounds,
    is_within_deadband,
    match_option,
    snap_and_clamp_value,
)


def test_foxess_hold_battery():
    """Test holding battery engages Back-up mode and resets forced charge power to 0W."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use"
    state_mode.attributes = {"options": ["Self Use", "Feed-in First", "Back-up"]}

    state_power = MagicMock()
    state_power.state = "3000.0"

    def get_state(entity_id):
        if entity_id == "select.foxess_work_mode":
            return state_mode
        if entity_id == "number.foxess_force_charge_power":
            return state_power
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    inverter = FoxessInverter(hass, config)
    asyncio.run(inverter.async_hold_battery())

    # Check work mode set to Back-up
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.foxess_work_mode", "option": "Back-up"},
        blocking=True,
    )
    # Check force charge power reset to 0W
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 0.0},
        blocking=True,
    )


def test_foxess_self_consumption():
    """Test restoring self-consumption sets Self Use mode and resets forced charge power."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Back-up"
    state_mode.attributes = {"options": ["Self Use", "Feed-in First", "Back-up"]}

    state_power = MagicMock()
    state_power.state = "2000.0"

    def get_state(entity_id):
        if entity_id == "select.foxess_work_mode":
            return state_mode
        if entity_id == "number.foxess_force_charge_power":
            return state_power
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    inverter = FoxessInverter(hass, config)
    asyncio.run(inverter.async_self_consumption())

    # Check work mode set to Self Use
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.foxess_work_mode", "option": "Self Use"},
        blocking=True,
    )
    # Check force charge power reset to 0W
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 0.0},
        blocking=True,
    )


def test_foxess_force_charge():
    """Test force charging sets target power in Watts and Back-up / Charge mode."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use"
    state_mode.attributes = {"options": ["Self Use", "Feed-in First", "Back-up"]}

    state_power = MagicMock()
    state_power.state = "0.0"

    def get_state(entity_id):
        if entity_id == "select.foxess_work_mode":
            return state_mode
        if entity_id == "number.foxess_force_charge_power":
            return state_power
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    inverter = FoxessInverter(hass, config)
    asyncio.run(inverter.async_charge_battery(4500))

    # Check force charge power set to 4500W
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 4500.0},
        blocking=True,
    )
    # Check work mode set to Back-up
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.foxess_work_mode", "option": "Back-up"},
        blocking=True,
    )


def test_foxess_force_export():
    """Test force export sets Feed-in First mode and 0W forced charge."""
    hass = MagicMock()
    hass.services.async_call = AsyncMock()

    state_mode = MagicMock()
    state_mode.state = "Self Use"
    state_mode.attributes = {"options": ["Self Use", "Feed-in First", "Back-up"]}

    state_power = MagicMock()
    state_power.state = "2500.0"

    def get_state(entity_id):
        if entity_id == "select.foxess_work_mode":
            return state_mode
        if entity_id == "number.foxess_force_charge_power":
            return state_power
        return None

    hass.states.get = MagicMock(side_effect=get_state)

    config = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    inverter = FoxessInverter(hass, config)
    asyncio.run(inverter.async_export_to_grid(5000))

    # Check work mode set to Feed-in First
    hass.services.async_call.assert_any_call(
        "select",
        "select_option",
        {"entity_id": "select.foxess_work_mode", "option": "Feed-in First"},
        blocking=True,
    )
    # Check force charge power reset to 0W
    hass.services.async_call.assert_any_call(
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 0.0},
        blocking=True,
    )



def _make_state(state_val, attrs=None):
    st = MagicMock()
    st.state = state_val
    st.attributes = {} if attrs is None else attrs
    return st


def _make_hass(states_map):
    hass = MagicMock()
    hass.services.async_call = AsyncMock()
    hass.states.get = MagicMock(side_effect=lambda eid: states_map.get(eid))
    return hass


def _full_foxess_config():
    return {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
        CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER: "number.foxess_force_discharge_power",
        CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT: "number.foxess_export_power_limit",
    }


def _service_calls(hass):
    return [
        (c.args[0], c.args[1], c.args[2])
        for c in hass.services.async_call.call_args_list
    ]


def test_foxess_unit_conversion_kw_and_w_passthrough():
    """Edge cases 1 & 2: W -> kW conversion and W -> W passthrough."""
    # 1. W -> kW conversion
    states_kw = {
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8, "step": 0.1}
        ),
    }
    hass_kw = _make_hass(states_kw)
    inv_kw = FoxessInverter(hass_kw, _full_foxess_config())
    asyncio.run(inv_kw.async_charge_battery(4500))
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 4.5},
    ) in _service_calls(hass_kw)

    # 2. W -> W passthrough
    states_w = {
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "W", "min": 0, "max": 8000, "step": 100}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "W", "min": 0, "max": 8000, "step": 100}
        ),
    }
    hass_w = _make_hass(states_w)
    inv_w = FoxessInverter(hass_w, _full_foxess_config())
    asyncio.run(inv_w.async_charge_battery(4500))
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 4500.0},
    ) in _service_calls(hass_w)


def test_foxess_missing_unit_inference_and_legacy_magicmock():
    """Edge cases 3, 4 & 5: inferred kW/W without unit_of_measurement and legacy MagicMock attrs."""
    charge_only_cfg = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }

    # 3. Missing unit inferred kW (max=8)
    hass_inf_kw = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge"]}),
        "number.foxess_force_charge_power": _make_state("0", {"max": 8}),
    })
    inv_inf_kw = FoxessInverter(hass_inf_kw, charge_only_cfg)
    asyncio.run(inv_inf_kw.async_charge_battery(3200))
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 3.2},
    ) in _service_calls(hass_inf_kw)

    # 4. Missing unit inferred W (max=8000)
    hass_inf_w = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge"]}),
        "number.foxess_force_charge_power": _make_state("0", {"max": 8000}),
    })
    inv_inf_w = FoxessInverter(hass_inf_w, charge_only_cfg)
    asyncio.run(inv_inf_w.async_charge_battery(3200))
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 3200.0},
    ) in _service_calls(hass_inf_w)

    # 5. Legacy MagicMock attributes -> defaults to W, writes 4500.0
    mock_power_state = MagicMock()
    mock_power_state.state = "0.0"
    # mock_power_state.attributes is a MagicMock (not a dict)
    hass_mock = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge"]}),
        "number.foxess_force_charge_power": mock_power_state,
    })
    inv_mock = FoxessInverter(hass_mock, charge_only_cfg)
    asyncio.run(inv_mock.async_charge_battery(4500))
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 4500.0},
    ) in _service_calls(hass_mock)


def test_foxess_unsupported_unit_blocks_writes():
    """Edge case 6: unsupported explicit units ('A', '%', 'PLN/kWh') -> 0 writes, returns False."""
    for bad_unit in ("A", "%", "PLN/kWh"):
        states = {
            "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
            "number.foxess_force_charge_power": _make_state(
                "0.0", {"unit_of_measurement": bad_unit, "min": 0, "max": 100, "step": 1}
            ),
            "number.foxess_force_discharge_power": _make_state(
                "0.0", {"unit_of_measurement": bad_unit, "min": 0, "max": 100, "step": 1}
            ),
        }
        hass = _make_hass(states)
        inv = FoxessInverter(hass, _full_foxess_config())

        res_num = asyncio.run(inv._safe_set_number("number.foxess_force_charge_power", 4500))
        assert res_num is False
        asyncio.run(inv.async_charge_battery(4500))
        asyncio.run(inv.async_export_to_grid(4500))
        assert hass.services.async_call.call_count == 0
        assert inv.write_count == 0


def test_foxess_bounds_clamping_step_snapping_and_corrupt_bounds():
    """Edge cases 7, 8 & 9: max clamping, step snapping, non-zero min, -0.0 normalization, min > max."""
    fd_zero = _make_state("0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1})

    # 7. max clamping: 10000 W on max=8.0 kW -> 8.0
    hass_max = _make_hass({
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": fd_zero,
    })
    inv_max = FoxessInverter(hass_max, _full_foxess_config())
    asyncio.run(inv_max.async_charge_battery(10000))
    assert _service_calls(hass_max) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 8.0})
    ]

    # 8a. 4560 W, min=0, max=8, step=0.1 -> 4.6
    hass_8a = _make_hass({
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": fd_zero,
    })
    inv_8a = FoxessInverter(hass_8a, _full_foxess_config())
    asyncio.run(inv_8a.async_charge_battery(4560))
    assert _service_calls(hass_8a) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4.6})
    ]

    # 8b. 50 W, min=0.5, max=8, step=0.2 -> 0.5
    hass_8b = _make_hass({
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "1.0", {"unit_of_measurement": "kW", "min": 0.5, "max": 8, "step": 0.2}
        ),
        "number.foxess_force_discharge_power": fd_zero,
    })
    inv_8b = FoxessInverter(hass_8b, _full_foxess_config())
    asyncio.run(inv_8b.async_charge_battery(50))
    assert _service_calls(hass_8b) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.5})
    ]

    # 8c. 7990 W, min=0, max=8.0, step=0.3 -> 7.8 (never 8.1)
    hass_8c = _make_hass({
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.3}
        ),
        "number.foxess_force_discharge_power": fd_zero,
    })
    inv_8c = FoxessInverter(hass_8c, _full_foxess_config())
    asyncio.run(inv_8c.async_charge_battery(7990))
    assert _service_calls(hass_8c) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 7.8})
    ]

    # 8d. -0.0 normalized to +0.0
    norm_zero = snap_and_clamp_value(-0.0, 0.0, 8.0, 0.1)
    assert norm_zero == 0.0
    assert math.copysign(1.0, norm_zero) == 1.0

    # 9. Corrupt bounds min > max -> 0 writes
    assert snap_and_clamp_value(4.5, 10.0, 5.0, 0.1) is None
    hass_corrupt = _make_hass({
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 10.0, "max": 5.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": fd_zero,
    })
    inv_corrupt = FoxessInverter(hass_corrupt, _full_foxess_config())
    asyncio.run(inv_corrupt.async_charge_battery(4500))
    assert hass_corrupt.services.async_call.call_count == 0
    assert inv_corrupt.write_count == 0


def test_foxess_invalid_and_non_positive_power_rejected():
    """Edge case 10: invalid or non-positive power values produce 0 writes and no exceptions."""
    invalid_values = [
        None,
        True,
        False,
        float("nan"),
        float("inf"),
        float("-inf"),
        "abc",
        0,
        -1500,
    ]
    states = {
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Force Charge", "Force Discharge"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())

    for bad_val in invalid_values:
        asyncio.run(inv.async_charge_battery(bad_val))
        asyncio.run(inv.async_export_to_grid(bad_val))

    assert hass.services.async_call.call_count == 0
    assert inv.write_count == 0


def test_foxess_kw_deadband_hysteresis():
    """Edge case 11: kW deadband hysteresis (50 W active / 25 W zero)."""
    states = {
        "select.foxess_work_mode": _make_state("Force Charge", {"options": ["Self Use", "Back-up", "Force Charge"]}),
        "number.foxess_force_charge_power": _make_state(
            "4.50", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.01}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.00", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.01}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())

    # 4540 W -> 4.54 kW vs curr 4.50 kW (diff 0.04 < 0.05) -> skipped
    asyncio.run(inv.async_charge_battery(4540))
    assert hass.services.async_call.call_count == 0

    # 4560 W -> 4.56 kW vs curr 4.50 kW (diff 0.06 >= 0.05) -> writes 4.56
    asyncio.run(inv.async_charge_battery(4560))
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4.56})
    ]

    # hold_battery() with curr="0.1" (diff 0.1 >= 0.025 kW) -> writes 0.0
    hass.services.async_call.reset_mock()
    states["number.foxess_force_charge_power"].state = "0.1"
    asyncio.run(inv.async_hold_battery())
    assert (
        "number",
        "set_value",
        {"entity_id": "number.foxess_force_charge_power", "value": 0.0},
    ) in _service_calls(hass)

    # hold_battery() when already in Back-up and curr="0.02" (< 0.025 kW) -> skipped
    hass.services.async_call.reset_mock()
    states["select.foxess_work_mode"].state = "Back-up"
    states["number.foxess_force_charge_power"].state = "0.02"
    asyncio.run(inv.async_hold_battery())
    assert hass.services.async_call.call_count == 0


def test_foxess_force_charge_priority_order_and_fallback():
    """Edge case 12: Force Charge beats Back-up regardless of options order; write order; Back-up fallback."""
    states = {
        "select.foxess_work_mode": _make_state(
            "Self Use", {"options": ["Back-up", "Force Charge", "Self Use"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "2.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())
    asyncio.run(inv.async_charge_battery(4500))

    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 0.0}),
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4.5}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Force Charge"}),
    ]

    # Fallback to Back-up when Force Charge is absent
    hass.services.async_call.reset_mock()
    states["select.foxess_work_mode"].attributes = {"options": ["Self Use", "Back-up", "Feed-in First"]}
    states["number.foxess_force_discharge_power"].state = "0.0"
    states["number.foxess_force_charge_power"].state = "0.0"
    asyncio.run(inv.async_charge_battery(4500))
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4.5}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Back-up"}),
    ]


def test_foxess_force_discharge_priority_order_and_fallback():
    """Edge case 13: Force Discharge beats Feed-in First regardless of options order; write order; Feed-in First fallback."""
    states = {
        "select.foxess_work_mode": _make_state(
            "Self Use", {"options": ["Feed-in First", "Force Discharge", "Self Use"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "1.5", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())
    asyncio.run(inv.async_export_to_grid(5000))

    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.0}),
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 5.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Force Discharge"}),
    ]

    # Fallback to Feed-in First when Force Discharge is absent
    hass.services.async_call.reset_mock()
    states["select.foxess_work_mode"].attributes = {"options": ["Self Use", "Back-up", "Feed-in First"]}
    states["number.foxess_force_charge_power"].state = "0.0"
    states["number.foxess_force_discharge_power"].state = "0.0"
    asyncio.run(inv.async_export_to_grid(5000))
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 5.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Feed-in First"}),
    ]


def test_foxess_unknown_select_options_no_blind_fallback():
    """Edge case 14: unknown or missing select options trigger 0 select_option calls."""
    for opts in (["Custom A", "Custom B"], [], None):
        states = {
            "select.foxess_work_mode": _make_state("Custom A", {"options": opts}),
            "number.foxess_force_charge_power": _make_state("0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8}),
            "number.foxess_force_discharge_power": _make_state("0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8}),
        }
        hass = _make_hass(states)
        inv = FoxessInverter(hass, _full_foxess_config())
        asyncio.run(inv.async_hold_battery())
        asyncio.run(inv.async_self_consumption())
        asyncio.run(inv.async_charge_battery(4500))
        asyncio.run(inv.async_export_to_grid(4500))

        select_calls = [c for c in _service_calls(hass) if c[0] == "select"]
        assert select_calls == []


def test_foxess_case_insensitive_select_deduplication():
    """Edge case 15: case-insensitive select deduplication avoids redundant writes."""
    states = {
        "select.foxess_work_mode": _make_state(
            "Force Charge", {"options": ["Self Use", "Back-up", "Force Charge", "Force Discharge"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "4.5", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())

    # Already "Force Charge" (exact match) -> 0 writes
    asyncio.run(inv.async_charge_battery(4500))
    assert hass.services.async_call.call_count == 0

    # Already "self use" (lowercase) with zeroed limits -> 0 writes
    states["select.foxess_work_mode"].state = "self use"
    states["number.foxess_force_charge_power"].state = "0.0"
    asyncio.run(inv.async_self_consumption())
    assert hass.services.async_call.call_count == 0

    # Already "FORCE DISCHARGE" (uppercase) with matching limits -> 0 writes
    states["select.foxess_work_mode"].state = "FORCE DISCHARGE"
    states["number.foxess_force_discharge_power"].state = "5.0"
    asyncio.run(inv.async_export_to_grid(5000))
    assert hass.services.async_call.call_count == 0


def test_foxess_ensure_export_limit_w_kw_caching_and_unavailable():
    """Edge case 16: async_ensure_export_limit W & kW, session caching, unavailable stays unverified, >= target skips."""
    # (a) W unit + session caching
    states_w = {
        "number.foxess_export_power_limit": _make_state(
            "5000", {"unit_of_measurement": "W", "min": 0, "max": 12000, "step": 100}
        )
    }
    hass_w = _make_hass(states_w)
    inv_w = FoxessInverter(hass_w, _full_foxess_config())
    asyncio.run(inv_w.async_ensure_export_limit(10000))
    assert inv_w._verified_export_limit_w == 10000.0
    assert _service_calls(hass_w) == [
        ("number", "set_value", {"entity_id": "number.foxess_export_power_limit", "value": 10000.0})
    ]
    # Second call is cached even if state looks lower
    hass_w.services.async_call.reset_mock()
    asyncio.run(inv_w.async_ensure_export_limit(10000))
    assert hass_w.services.async_call.call_count == 0

    # (b) kW unit clamped to entity max=8.0
    states_kw = {
        "number.foxess_export_power_limit": _make_state(
            "5.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        )
    }
    hass_kw = _make_hass(states_kw)
    inv_kw = FoxessInverter(hass_kw, _full_foxess_config())
    asyncio.run(inv_kw.async_ensure_export_limit(10000))
    assert inv_kw._verified_export_limit_w == 10000.0
    assert _service_calls(hass_kw) == [
        ("number", "set_value", {"entity_id": "number.foxess_export_power_limit", "value": 8.0})
    ]

    # (c) Unavailable / unknown / missing stays unverified
    for unavail in ("unavailable", "unknown", None):
        states_u = (
            {}
            if unavail is None
            else {
                "number.foxess_export_power_limit": _make_state(
                    unavail, {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
                )
            }
        )
        hass_u = _make_hass(states_u)
        inv_u = FoxessInverter(hass_u, _full_foxess_config())
        asyncio.run(inv_u.async_ensure_export_limit(10000))
        assert inv_u._verified_export_limit_w is None
        assert hass_u.services.async_call.call_count == 0

    # (d) Already >= target skips write and marks verified
    states_ok = {
        "number.foxess_export_power_limit": _make_state(
            "8.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        )
    }
    hass_ok = _make_hass(states_ok)
    inv_ok = FoxessInverter(hass_ok, _full_foxess_config())
    asyncio.run(inv_ok.async_ensure_export_limit(10000))
    assert hass_ok.services.async_call.call_count == 0
    assert inv_ok._verified_export_limit_w == 10000.0


def test_foxess_observer_mode_zero_writes():
    """Edge case 17: observer mode blocks all 5 public methods and leaves _verified_export_limit_w None."""
    states = {
        "select.foxess_work_mode": _make_state(
            "Self Use", {"options": ["Self Use", "Back-up", "Force Charge", "Force Discharge"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "3.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "2.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_export_power_limit": _make_state(
            "1.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())
    inv.set_observer_only_mode(True)

    asyncio.run(inv.async_hold_battery())
    asyncio.run(inv.async_self_consumption())
    asyncio.run(inv.async_charge_battery(4500))
    asyncio.run(inv.async_export_to_grid(4500))
    asyncio.run(inv.async_ensure_export_limit(10000))

    assert hass.services.async_call.call_count == 0
    assert inv.write_count == 0
    assert inv._verified_export_limit_w is None


def test_foxess_unavailable_unknown_missing_entities():
    """Edge case 18: unavailable, unknown, and missing entities produce 0 writes and no exceptions."""
    for state_val in (None, "unavailable", "unknown"):
        if state_val is None:
            states = {}
        else:
            states = {
                "select.foxess_work_mode": _make_state(
                    state_val, {"options": ["Self Use", "Back-up", "Force Charge", "Force Discharge"]}
                ),
                "number.foxess_force_charge_power": _make_state(
                    state_val, {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
                ),
                "number.foxess_force_discharge_power": _make_state(
                    state_val, {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
                ),
                "number.foxess_export_power_limit": _make_state(
                    state_val, {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
                ),
            }
        hass = _make_hass(states)
        inv = FoxessInverter(hass, _full_foxess_config())

        asyncio.run(inv.async_hold_battery())
        asyncio.run(inv.async_self_consumption())
        asyncio.run(inv.async_charge_battery(4500))
        asyncio.run(inv.async_export_to_grid(4500))
        asyncio.run(inv.async_ensure_export_limit(10000))

        assert hass.services.async_call.call_count == 0
        assert inv.write_count == 0
        assert inv.is_in_self_consumption() is False


def test_foxess_legacy_config_backward_compatibility():
    """Edge case 19: legacy ConfigEntry with only work_mode + force_charge_power works cleanly."""
    legacy_config = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    states = {
        "select.foxess_work_mode": _make_state(
            "Self Use", {"options": ["Self Use", "Feed-in First", "Back-up"]}
        ),
        "number.foxess_force_charge_power": _make_state("0.0"),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, legacy_config)

    assert inv.is_in_self_consumption() is True

    asyncio.run(inv.async_charge_battery(4500))
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4500.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Back-up"}),
    ]

    hass.services.async_call.reset_mock()
    states["select.foxess_work_mode"].state = "Back-up"
    states["number.foxess_force_charge_power"].state = "4500.0"
    asyncio.run(inv.async_export_to_grid(5000))
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Feed-in First"}),
    ]

    hass.services.async_call.reset_mock()
    asyncio.run(inv.async_ensure_export_limit(10000))
    assert hass.services.async_call.call_count == 0


def test_foxess_exit_force_discharge_and_is_in_self_consumption():
    """Edge case 20: HOLD/Self Use exit from Force Discharge zeroes both limits first; is_in_self_consumption checks."""
    # Exit from Force Discharge via async_hold_battery
    states_hold = {
        "select.foxess_work_mode": _make_state(
            "Force Discharge", {"options": ["Self Use", "Back-up", "Force Charge", "Force Discharge"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "2.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "5.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass_hold = _make_hass(states_hold)
    inv_hold = FoxessInverter(hass_hold, _full_foxess_config())
    assert inv_hold.is_in_self_consumption() is False

    asyncio.run(inv_hold.async_hold_battery())
    assert _service_calls(hass_hold) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.0}),
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 0.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Back-up"}),
    ]

    # Exit from Force Discharge via async_self_consumption
    states_sc = {
        "select.foxess_work_mode": _make_state(
            "Force Discharge", {"options": ["Self Use", "Back-up", "Force Charge", "Force Discharge"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "1.5", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "4.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass_sc = _make_hass(states_sc)
    inv_sc = FoxessInverter(hass_sc, _full_foxess_config())
    asyncio.run(inv_sc.async_self_consumption())
    assert _service_calls(hass_sc) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.0}),
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 0.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Self Use"}),
    ]

    # is_in_self_consumption truth table
    states_sc["select.foxess_work_mode"].state = "Self Use"
    # Non-zero force_charge (> 25 W deadband) -> False
    states_sc["number.foxess_force_charge_power"].state = "0.5"
    states_sc["number.foxess_force_discharge_power"].state = "0.0"
    assert inv_sc.is_in_self_consumption() is False

    # Non-zero force_discharge (> 25 W deadband) -> False
    states_sc["number.foxess_force_charge_power"].state = "0.0"
    states_sc["number.foxess_force_discharge_power"].state = "0.5"
    assert inv_sc.is_in_self_consumption() is False

    # Both zeroed in Self Use -> True
    states_sc["number.foxess_force_discharge_power"].state = "0.0"
    assert inv_sc.is_in_self_consumption() is True

    # Within 25 W zero deadband (e.g. 0.02 kW) -> True
    states_sc["number.foxess_force_charge_power"].state = "0.02"
    assert inv_sc.is_in_self_consumption() is True



def test_foxess_r1_mode_transition_deadlock_fixed():
    """Review 1 #1: Back-up -> Force Charge and Feed-in First -> Force Discharge transitions succeed."""
    all_opts = ["Self Use", "Feed-in First", "Back-up", "Force Charge", "Force Discharge"]
    states_charge = {
        "select.foxess_work_mode": _make_state("Back-up", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass_c = _make_hass(states_charge)
    inv_c = FoxessInverter(hass_c, _full_foxess_config())
    asyncio.run(inv_c.async_charge_battery(4000))
    assert _service_calls(hass_c) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 4.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Force Charge"}),
    ]

    states_export = {
        "select.foxess_work_mode": _make_state("Feed-in First", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    }
    hass_e = _make_hass(states_export)
    inv_e = FoxessInverter(hass_e, _full_foxess_config())
    asyncio.run(inv_e.async_export_to_grid(4000))
    assert _service_calls(hass_e) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 4.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Force Discharge"}),
    ]


def test_foxess_r1_legacy_missing_power_register_mode_fallback():
    """Review 1 #2: missing force_discharge_power falls back to Feed-in First; missing force_charge_power falls back to Back-up."""
    all_opts = ["Self Use", "Feed-in First", "Back-up", "Force Charge", "Force Discharge"]

    # Export without force_discharge_power configured -> must use Feed-in First, not Force Discharge
    cfg_no_fd = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
    }
    hass_no_fd = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state("2.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0}),
    })
    inv_no_fd = FoxessInverter(hass_no_fd, cfg_no_fd)
    asyncio.run(inv_no_fd.async_export_to_grid(5000))
    assert _service_calls(hass_no_fd) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_charge_power", "value": 0.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Feed-in First"}),
    ]

    # Charge without force_charge_power configured -> must use Back-up, not Force Charge
    cfg_no_fc = {
        CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
        CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER: "number.foxess_force_discharge_power",
    }
    hass_no_fc = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": all_opts}),
        "number.foxess_force_discharge_power": _make_state("2.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0}),
    })
    inv_no_fc = FoxessInverter(hass_no_fc, cfg_no_fc)
    asyncio.run(inv_no_fc.async_charge_battery(4000))
    assert _service_calls(hass_no_fc) == [
        ("number", "set_value", {"entity_id": "number.foxess_force_discharge_power", "value": 0.0}),
        ("select", "select_option", {"entity_id": "select.foxess_work_mode", "option": "Back-up"}),
    ]


def test_foxess_r1_partial_failure_and_zero_snap_abort():
    """Review 1 #3: unavailable registers or zero-snapped power abort mode switching."""
    all_opts = ["Self Use", "Feed-in First", "Back-up", "Force Charge", "Force Discharge"]

    # 3a. force_charge_power unavailable -> must NOT switch work_mode to Force Charge
    hass_fc_unavail = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "unavailable", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    })
    inv_fc_unavail = FoxessInverter(hass_fc_unavail, _full_foxess_config())
    asyncio.run(inv_fc_unavail.async_charge_battery(4000))
    assert hass_fc_unavail.services.async_call.call_count == 0

    # 3b. force_discharge_power unavailable -> must NOT write force_charge_power or switch work_mode
    hass_fd_unavail = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "unavailable", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    })
    inv_fd_unavail = FoxessInverter(hass_fd_unavail, _full_foxess_config())
    asyncio.run(inv_fd_unavail.async_charge_battery(4000))
    assert hass_fd_unavail.services.async_call.call_count == 0

    # 3c. async_charge_battery(10) on kW entity with step=0.1 snaps to 0.0 -> must NOT enter Force Charge
    hass_zero_snap = _make_hass({
        "select.foxess_work_mode": _make_state("Self Use", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    })
    inv_zero_snap = FoxessInverter(hass_zero_snap, _full_foxess_config())
    asyncio.run(inv_zero_snap.async_charge_battery(10))
    asyncio.run(inv_zero_snap.async_export_to_grid(10))
    assert hass_zero_snap.services.async_call.call_count == 0

    # 3d. async_hold_battery / async_self_consumption abort mode switch if register reset fails
    hass_hold_fail = _make_hass({
        "select.foxess_work_mode": _make_state("Force Discharge", {"options": all_opts}),
        "number.foxess_force_charge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "unavailable", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        ),
    })
    inv_hold_fail = FoxessInverter(hass_hold_fail, _full_foxess_config())
    asyncio.run(inv_hold_fail.async_hold_battery())
    asyncio.run(inv_hold_fail.async_self_consumption())
    assert hass_hold_fail.services.async_call.call_count == 0


def test_foxess_r1_decimal_deadband_boundary_alignment():
    """Review 1 #4: Decimal deadband boundary alignment without float jitter."""
    assert is_within_deadband(1.0, 1.05, 50.0, "kW") is True
    assert is_within_deadband(0.025, 0.0, 25.0, "kW") is True
    assert is_within_deadband(0.026, 0.0, 25.0, "kW") is False

    states = {
        "select.foxess_work_mode": _make_state(
            "Force Charge", {"options": ["Self Use", "Back-up", "Force Charge"]}
        ),
        "number.foxess_force_charge_power": _make_state(
            "1.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.01}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.01}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())

    # 1.0 vs 1.05 kW (exact 50 W boundary) -> skipped
    asyncio.run(inv.async_charge_battery(1050))
    assert hass.services.async_call.call_count == 0

    # 0.025 kW in Back-up (exact 25 W boundary) -> hold_battery skipped
    states["select.foxess_work_mode"].state = "Back-up"
    states["number.foxess_force_charge_power"].state = "0.025"
    asyncio.run(inv.async_hold_battery())
    assert hass.services.async_call.call_count == 0

    # 0.025 kW in Self Use -> is_in_self_consumption() aligned True; 0.026 -> False
    states["select.foxess_work_mode"].state = "Self Use"
    assert inv.is_in_self_consumption() is True
    states["number.foxess_force_charge_power"].state = "0.026"
    assert inv.is_in_self_consumption() is False


def test_foxess_r1_positive_min_val_effective_zero():
    """Review 1 #5: positive min_val (e.g. min=0.1 kW) counts as effective zero in is_in_self_consumption."""
    states = {
        "select.foxess_work_mode": _make_state("Self Use", {"options": ["Self Use", "Back-up"]}),
        "number.foxess_force_charge_power": _make_state(
            "0.1", {"unit_of_measurement": "kW", "min": 0.1, "max": 8.0, "step": 0.1}
        ),
        "number.foxess_force_discharge_power": _make_state(
            "0.1", {"unit_of_measurement": "kW", "min": 0.1, "max": 8.0, "step": 0.1}
        ),
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())
    assert inv.is_in_self_consumption() is True

    # Already at min=0.1 -> async_self_consumption skips writes
    asyncio.run(inv.async_self_consumption())
    assert hass.services.async_call.call_count == 0

    # Above min + 25 W deadband -> False
    states["number.foxess_force_charge_power"].state = "0.2"
    assert inv.is_in_self_consumption() is False


def test_foxess_r1_verified_export_limit_escalation():
    """Review 1 #6: caching 5000 W when current is 6.0 kW still allows raising to 10000 W (clamped 8.0 kW)."""
    states = {
        "number.foxess_export_power_limit": _make_state(
            "6.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
        )
    }
    hass = _make_hass(states)
    inv = FoxessInverter(hass, _full_foxess_config())

    asyncio.run(inv.async_ensure_export_limit(5000))
    assert inv._verified_export_limit_w == 5000.0
    assert hass.services.async_call.call_count == 0

    asyncio.run(inv.async_ensure_export_limit(10000))
    assert inv._verified_export_limit_w == 10000.0
    assert _service_calls(hass) == [
        ("number", "set_value", {"entity_id": "number.foxess_export_power_limit", "value": 8.0})
    ]


def test_foxess_r1_detect_power_unit_and_mapping_proxy():
    """Review 1 #7: non-string unit_of_measurement returns None; MappingProxyType works identically to dict."""
    assert detect_power_unit({"unit_of_measurement": 123, "max": 8}) is None
    assert detect_power_unit({"unit_of_measurement": True, "max": 8000}) is None

    proxy_kw = MappingProxyType({"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1})
    proxy_inferred_kw = MappingProxyType({"max": 8})
    proxy_inferred_w = MappingProxyType({"max": 8000})
    assert detect_power_unit(proxy_kw) == "kW"
    assert detect_power_unit(proxy_inferred_kw) == "kW"
    assert detect_power_unit(proxy_inferred_w) == "W"
    assert get_number_bounds(proxy_kw) == (0.0, 8.0, 0.1)


def test_foxess_r1_snap_and_clamp_edge_cases():
    """Review 1 #8: fractional min_val, step > range, and non-finite bounds/step."""
    # Fractional min_val
    assert snap_and_clamp_value(1.25, 0.05, 10.0, 1.0) == 1.05
    # step > (max - min) ignores bogus step instead of snapping to 0.0
    assert snap_and_clamp_value(10000.0, 0.0, 10000.0, 1e8) == 10000.0
    # Non-finite min/max/step handled safely
    assert snap_and_clamp_value(5.0, float("nan"), 10.0, 0.1) is None
    assert snap_and_clamp_value(5.0, 0.0, float("inf"), 0.1) is None
    assert snap_and_clamp_value(5.0, 0.0, 10.0, float("nan")) == 5.0
    assert snap_and_clamp_value(5.0, 0.0, 10.0, float("inf")) == 5.0


def test_foxess_r1_match_option_blank_and_nonfinite_state():
    """Review 1 #9 & #10: match_option rejects empty/whitespace candidates; NaN/inf number state refused."""
    assert match_option(["Force Charge", "  "], ("",)) is None
    assert match_option(["Force Charge", "  "], ("   ",)) is None

    for bad_state in ("NaN", "nan", "inf", "-inf"):
        states = {
            "select.foxess_work_mode": _make_state(
                "Self Use", {"options": ["Self Use", "Force Charge"]}
            ),
            "number.foxess_force_charge_power": _make_state(
                bad_state, {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
            ),
            "number.foxess_force_discharge_power": _make_state(
                "0.0", {"unit_of_measurement": "kW", "min": 0, "max": 8.0, "step": 0.1}
            ),
        }
        hass = _make_hass(states)
        inv = FoxessInverter(hass, _full_foxess_config())
        asyncio.run(inv.async_charge_battery(4000))
        assert hass.services.async_call.call_count == 0
        assert inv.write_count == 0



def test_foxess_ha_wiring_contracts_config_flow_and_translations():
    """Iteration 2 HA wiring: contracts, config_flow schema/fields, and translations parity."""
    import json
    from pathlib import Path
    from unittest.mock import patch
    from custom_components.smart_storage_ems import config_flow
    from custom_components.smart_storage_ems.const import (
        CONF_MIN_EXPORT_LIMIT,
        INVERTER_TYPE_FOXESS,
    )
    from custom_components.smart_storage_ems.contracts import CONTRACT_REGISTRY

    # 1. CONTRACT_REGISTRY checks
    contracts_by_key = {c.conf_key: c for c in CONTRACT_REGISTRY}
    for key in (
        CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
        CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    ):
        assert key in contracts_by_key, f"{key} missing from CONTRACT_REGISTRY"
        c = contracts_by_key[key]
        assert c.is_critical is False
        assert c.applicable_inverters == [INVERTER_TYPE_FOXESS]
        assert c.expected_ha_domains == ["number"]

    # 2. INVERTER_STEP_FIELDS checks
    assert CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER in config_flow.INVERTER_STEP_FIELDS
    assert CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT in config_flow.INVERTER_STEP_FIELDS

    # 3. _build_inverter_actuators_schema_dict(INVERTER_TYPE_FOXESS, {}) checks
    with patch.object(config_flow.vol, "Optional", side_effect=lambda key, **kw: key):
        schema_dict = config_flow._build_inverter_actuators_schema_dict(INVERTER_TYPE_FOXESS, {})
    for expected_key in (
        CONF_FOXESS_SELECT_WORK_MODE,
        CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
        CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
        CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
        CONF_MIN_EXPORT_LIMIT,
    ):
        assert expected_key in schema_dict, f"{expected_key} missing from FoxESS actuators schema"

    # 4. strings.json, translations/en.json, translations/pl.json checks
    base_dir = Path(__file__).resolve().parent.parent / "custom_components" / "smart_storage_ems"
    json_paths = [
        base_dir / "strings.json",
        base_dir / "translations" / "en.json",
        base_dir / "translations" / "pl.json",
    ]
    for path in json_paths:
        parsed = json.loads(path.read_text(encoding="utf-8"))
        for root_key in ("config", "options"):
            step_data = parsed[root_key]["step"]["inverter_actuators"]["data"]
            assert "foxess_number_force_discharge_power" in step_data, (
                f"foxess_number_force_discharge_power missing in {path.name}:{root_key}"
            )
            assert "foxess_number_export_power_limit" in step_data, (
                f"foxess_number_export_power_limit missing in {path.name}:{root_key}"
            )
            assert isinstance(step_data["foxess_number_force_discharge_power"], str)
            assert step_data["foxess_number_force_discharge_power"].strip()
            assert isinstance(step_data["foxess_number_export_power_limit"], str)
            assert step_data["foxess_number_export_power_limit"].strip()

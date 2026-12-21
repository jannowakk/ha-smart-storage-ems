"""Unit tests for universal automatic kW -> W power sensor scaling."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import sys
from types import MappingProxyType, ModuleType, SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock

from homeassistant.util import dt as dt_util

from custom_components.smart_storage_ems.binary_sensor import SmartStoragePvSurplusBinarySensor
from custom_components.smart_storage_ems.const import (
    CONF_ENABLE_IMPORT_GUARD,
    CONF_IMPORT_GUARD_DURATION,
    CONF_IMPORT_GUARD_THRESHOLD,
    CONF_INVERTER_TYPE,
    CONF_LOAD_FORECAST_ATTR,
    CONF_LOAD_FORECAST_ENTITY,
    CONF_PV_FORECAST_ATTR,
    CONF_PV_FORECAST_ENTITY,
    CONF_SENSOR_BATTERY_POWER,
    CONF_SENSOR_GRID_IMPORT,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    INVERTER_TYPE_GENERIC,
    OPERATION_MODE_AUTO,
)
from custom_components.smart_storage_ems.contracts import validate_all_entities
from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator
from custom_components.smart_storage_ems.load_forecast import build_rolling_load_forecast
from custom_components.smart_storage_ems.load_observer import (
    _fetch_and_aggregate_days,
    aggregate_states_to_slots,
)
from custom_components.smart_storage_ems.power_units import (
    get_power_unit_multiplier,
    is_kw_unit,
    power_state_to_watts,
)
from custom_components.smart_storage_ems.pv_forecast import build_rolling_pv_forecast


def _make_hass(state_map: dict[str, Any]) -> MagicMock:
    hass = MagicMock()
    hass.states.get.side_effect = lambda eid: state_map.get(eid)

    def _create_task(coro):
        if asyncio.iscoroutine(coro):
            asyncio.run(coro)
        return MagicMock()

    hass.async_create_task.side_effect = _create_task
    return hass


def _state(val, unit: str | None = None, device_class: str | None = None, extra_attrs: dict | None = None, last_updated=None):
    attrs: dict = {}
    if unit is not None:
        attrs["unit_of_measurement"] = unit
    if device_class is not None:
        attrs["device_class"] = device_class
    if extra_attrs:
        attrs.update(extra_attrs)
    return SimpleNamespace(state=val, attributes=attrs, last_updated=last_updated)


def test_power_units_helpers() -> None:
    """Verify power_units.py unit matching, MappingProxyType support, and safe default handling."""
    for kw_unit in ("kW", "KW", "kilowatt", "kilowatts", " kW "):
        assert is_kw_unit({"unit_of_measurement": kw_unit}) is True
        assert get_power_unit_multiplier({"unit_of_measurement": kw_unit}) == 1000.0
        assert get_power_unit_multiplier(MappingProxyType({"unit_of_measurement": kw_unit})) == 1000.0

    for non_kw in ("W", "watt", "watts", "kWh", "PLN/kWh", "%", "", "   "):
        assert is_kw_unit({"unit_of_measurement": non_kw}) is False
        assert get_power_unit_multiplier({"unit_of_measurement": non_kw}) == 1.0
        assert get_power_unit_multiplier(MappingProxyType({"unit_of_measurement": non_kw})) == 1.0

    assert get_power_unit_multiplier({}) == 1.0
    assert get_power_unit_multiplier(MappingProxyType({})) == 1.0
    assert get_power_unit_multiplier(None) == 1.0
    assert get_power_unit_multiplier(MagicMock()) == 1.0
    assert get_power_unit_multiplier({"unit_of_measurement": 123}) == 1.0

    # Valid numeric conversions
    assert power_state_to_watts(_state("0.405", "kW")) == 405.0
    assert power_state_to_watts(SimpleNamespace(state=0.5, attributes=MappingProxyType({"unit_of_measurement": "kilowatts"}))) == 500.0
    assert power_state_to_watts(_state("405", "W")) == 405.0
    assert power_state_to_watts(_state("-0.25", "kW")) == -250.0

    # Invalid/unavailable inputs must return default untouched (never scaled by 1000)
    assert power_state_to_watts(None, default=400.0) == 400.0
    assert power_state_to_watts(None, default=None) is None
    for bad_val in (True, False, "nan", float("nan"), "inf", "-inf", float("inf"), "unavailable", "unknown", "", "none"):
        st = SimpleNamespace(state=bad_val, attributes=MappingProxyType({"unit_of_measurement": "kW"}))
        assert power_state_to_watts(st, default=400.0) == 400.0
        assert power_state_to_watts(st, default=None) is None


def test_contracts_kw_scaling_and_unit_rejections() -> None:
    """Verify semantic contracts for kW power sensors, range warnings, and invalid units."""
    state_map = {
        "sensor.pv": _state("1.25", "kW", "power"),
        "sensor.load": _state("0.405", "kW", "power"),
        "sensor.grid": _state("0.0024", "kW", "power"),
        "sensor.batt": _state("0.403", "kW", "power"),
    }
    hass = _make_hass(state_map)
    config = {
        CONF_INVERTER_TYPE: INVERTER_TYPE_GENERIC,
        CONF_SENSOR_PV_POWER: "sensor.pv",
        CONF_SENSOR_LOAD_POWER: "sensor.load",
        CONF_SENSOR_GRID_IMPORT: "sensor.grid",
        CONF_SENSOR_BATTERY_POWER: "sensor.batt",
    }
    results = validate_all_entities(hass, config)
    for ent_id in ("sensor.pv", "sensor.load", "sensor.grid", "sensor.batt"):
        res = results[ent_id]
        assert res["status"] == "OK", f"Expected OK for {ent_id}, got {res}"
        assert res["issue"] is None
        assert res["note"] == "Auto kW → W (×1000)"

    # 50 kW on CONF_SENSOR_LOAD_POWER -> 50000 W > 35000 W range -> WARNING
    hass_over = _make_hass({"sensor.load": _state("50", "kW", "power")})
    over_res = validate_all_entities(hass_over, {CONF_SENSOR_LOAD_POWER: "sensor.load"})["sensor.load"]
    assert over_res["status"] == "WARNING"

    # kWh on CONF_SENSOR_BATTERY_POWER -> CRITICAL
    hass_kwh = _make_hass({"sensor.batt": _state("10.5", "kWh", "power")})
    kwh_res = validate_all_entities(hass_kwh, {CONF_SENSOR_BATTERY_POWER: "sensor.batt"})["sensor.batt"]
    assert kwh_res["status"] == "CRITICAL"

    # %, A, V on power sensor -> CRITICAL
    for bad_unit in ("%", "A", "V"):
        hass_bad = _make_hass({"sensor.load": _state("12", bad_unit, "power")})
        bad_res = validate_all_entities(hass_bad, {CONF_SENSOR_LOAD_POWER: "sensor.load"})["sensor.load"]
        assert bad_res["status"] == "CRITICAL", f"Expected CRITICAL for unit {bad_unit}, got {bad_res}"

    # VECTOR_POWER in kW: [0.5, 0.8] * 24 -> scaled to 500-800 W -> OK
    hass_vec_ok = _make_hass({
        "sensor.load_fc": _state("0.5", "kW", extra_attrs={"list": [0.5, 0.8] * 24}),
    })
    vec_ok = validate_all_entities(
        hass_vec_ok,
        {CONF_LOAD_FORECAST_ENTITY: "sensor.load_fc", CONF_LOAD_FORECAST_ATTR: "list"},
    )["sensor.load_fc"]
    assert vec_ok["status"] == "OK"
    assert vec_ok["note"] == "Auto kW → W (×1000)"

    # VECTOR_POWER in kW with [0.001, 0.002] * 24 -> max 2.0 W < 15 W -> CRITICAL
    hass_vec_low = _make_hass({
        "sensor.load_fc": _state("0.001", "kW", extra_attrs={"list": [0.001, 0.002] * 24}),
    })
    vec_low = validate_all_entities(
        hass_vec_low,
        {CONF_LOAD_FORECAST_ENTITY: "sensor.load_fc", CONF_LOAD_FORECAST_ATTR: "list"},
    )["sensor.load_fc"]
    assert vec_low["status"] == "CRITICAL"


def test_coordinator_kw_power_import_guard_ledger_and_diagnostics() -> None:
    """Verify coordinator _get_power_w, _async_on_import_change, _async_energy_ledger_tick, and diagnostics."""
    state_map = {
        "sensor.soc": _state("80", "%", "battery"),
        "sensor.pv_kw": _state("1.25", "kW", "power"),
        "sensor.load_kw": _state("0.405", "kW", "power"),
        "sensor.load_w": _state("405", "W", "power"),
        "sensor.load_unavail_kw": _state("unavailable", "kW", "power"),
        "sensor.grid_kw": _state("0.35", "kW", "power"),
        "sensor.batt_kw": _state("0.5", "kW", "power"),
    }
    hass = _make_hass(state_map)
    config = {
        CONF_INVERTER_TYPE: INVERTER_TYPE_GENERIC,
        CONF_SENSOR_SOC: "sensor.soc",
        CONF_SENSOR_PV_POWER: "sensor.pv_kw",
        CONF_SENSOR_LOAD_POWER: "sensor.load_kw",
        CONF_SENSOR_GRID_IMPORT: "sensor.grid_kw",
        CONF_SENSOR_BATTERY_POWER: "sensor.batt_kw",
        CONF_ENABLE_IMPORT_GUARD: True,
        CONF_IMPORT_GUARD_THRESHOLD: 300.0,
        CONF_IMPORT_GUARD_DURATION: 0,
    }
    coord = SmartStorageCoordinator(hass, config)
    coord.operation_mode = OPERATION_MODE_AUTO
    coord._dynamic_min_soc = 0.15

    # 1. _get_power_w
    assert coord._get_power_w("sensor.load_kw", 0.0) == 405.0
    assert coord._get_power_w("sensor.load_w", 0.0) == 405.0
    assert coord._get_power_w("sensor.load_unavail_kw", 400.0) == 400.0
    assert coord._get_power_w(None, 400.0) == 400.0

    # 2. _async_on_import_change: 0.2 kW does NOT trigger 300 W guard; 1.5 kW DOES trigger
    coord.observer_only_mode = False
    asyncio.run(coord.inverter.async_hold_battery())
    assert coord.inverter.is_in_self_consumption() is False
    coord._async_on_import_change(SimpleNamespace(data={"new_state": _state("0.2", "kW", "power")}))
    assert coord.import_guard._trigger_count == 0

    coord._async_on_import_change(SimpleNamespace(data={"new_state": _state("1.5", "kW", "power")}))
    assert coord.import_guard._trigger_count == 1

    # 3. _async_energy_ledger_tick: 0.405 kW load -> 0.405 kW (not 0.000405 and not 405.0)
    recorded_samples = []

    async def _capture_sample(sample):
        recorded_samples.append(sample)
        return True

    coord.energy_ledger.async_record_tick = _capture_sample
    coord._buy_prices = [1.0] * 48
    coord._sell_prices = [0.4] * 48

    # Case A: fallback path without grid sensor (p_grid_kw = load_kw - pv_kw - batt_kw)
    coord.config.pop(CONF_SENSOR_GRID_IMPORT, None)
    state_map["sensor.pv_kw"] = _state("0.0", "kW", "power")
    state_map["sensor.batt_kw"] = _state("0.0", "kW", "power")
    coord._energy_last_tick = dt_util.now() - timedelta(minutes=1)
    asyncio.run(coord._async_energy_ledger_tick(None))
    assert len(recorded_samples) == 1
    assert abs(recorded_samples[0].grid_import_kw - 0.405) < 1e-6

    # Case B: with grid sensor in kW and battery in kW
    coord.config[CONF_SENSOR_GRID_IMPORT] = "sensor.grid_kw"
    state_map["sensor.grid_kw"] = _state("0.405", "kW", "power")
    state_map["sensor.batt_kw"] = _state("0.5", "kW", "power")
    coord._energy_last_tick = dt_util.now() - timedelta(minutes=1)
    asyncio.run(coord._async_energy_ledger_tick(None))
    assert len(recorded_samples) == 2
    assert abs(recorded_samples[1].grid_import_kw - 0.405) < 1e-6
    assert abs(recorded_samples[1].battery_discharge_kw - 0.5) < 1e-6

    # 4. get_diagnostics_data() live_sensors in W
    state_map["sensor.pv_kw"] = _state("1.25", "kW", "power")
    state_map["sensor.grid_kw"] = _state("0.35", "kW", "power")
    diag = coord.get_diagnostics_data()
    live = diag["live_sensors"]
    assert live["pv_power_w"] == 1250.0
    assert live["load_power_w"] == 405.0
    assert live["grid_import_w"] == 350.0


def test_binary_sensor_pv_surplus_with_kw_sensors() -> None:
    """Verify SmartStoragePvSurplusBinarySensor._compute_metrics scales kW PV & Load to W."""
    state_map = {
        "sensor.pv_kw": _state("3.5", "kW", "power"),
        "sensor.load_kw": _state("0.5", "kW", "power"),
        "sensor.soc": _state("96", "%", "battery"),
    }
    hass = _make_hass(state_map)
    coord = SmartStorageCoordinator(
        hass,
        {
            CONF_INVERTER_TYPE: INVERTER_TYPE_GENERIC,
            CONF_SENSOR_PV_POWER: "sensor.pv_kw",
            CONF_SENSOR_LOAD_POWER: "sensor.load_kw",
            CONF_SENSOR_SOC: "sensor.soc",
        },
    )
    entry = SimpleNamespace(entry_id="test_kw_entry", title="Smart Storage EMS")
    sensor = SmartStoragePvSurplusBinarySensor(coord, entry)

    pv_w, load_w, soc_pct, _, _, _ = sensor._compute_metrics()
    assert pv_w == 3500.0
    assert load_w == 500.0
    assert soc_pct == 96.0
    assert sensor.is_on is True
    attrs = sensor.extra_state_attributes
    assert attrs["dostepna_nadwyzka_w"] == 3000.0
    assert attrs["pv_power_w"] == 3500.0
    assert attrs["load_power_w"] == 500.0

    # Below 500 W surplus -> False
    state_map["sensor.pv_kw"] = _state("0.8", "kW", "power")
    pv_w2, load_w2, _, _, _, _ = sensor._compute_metrics()
    assert pv_w2 == 800.0
    assert load_w2 == 500.0
    assert sensor.is_on is False


def test_load_observer_mapping_proxy_and_unit_precedence() -> None:
    """Verify LoadObserver handles MappingProxyType kW attrs and explicit W precedence."""
    ts = datetime(2026, 12, 2, 10, 15, 0)  # slot 20

    # MappingProxyType({"unit_of_measurement": "kW"}) scales 0.5 kW -> 500 W
    st_proxy_kw = SimpleNamespace(
        state="0.5",
        attributes=MappingProxyType({"unit_of_measurement": "kW"}),
        last_updated=ts,
    )
    slots = aggregate_states_to_slots([st_proxy_kw])
    assert slots[20] == [500.0]

    # Explicit historical W overrides live kW fallback (unit_multiplier=1000.0) without double-multiplying
    st_explicit_w = SimpleNamespace(
        state="500",
        attributes=MappingProxyType({"unit_of_measurement": "W"}),
        last_updated=ts,
    )
    st_minimal_no_unit = SimpleNamespace(
        state="0.5",
        attributes=MappingProxyType({}),
        last_updated=ts,
    )
    slots_mixed = aggregate_states_to_slots([st_explicit_w, st_minimal_no_unit], unit_multiplier=1000.0)
    assert slots_mixed[20] == [500.0, 500.0]

    # End-to-end check on _fetch_and_aggregate_days with live MappingProxyType kW fallback
    hist_mod = ModuleType("homeassistant.components.recorder.history")
    hist_mod.get_significant_states = lambda *_args, **_kwargs: {
        "sensor.load_kw": [st_explicit_w, st_minimal_no_unit],
    }
    rec_mod = ModuleType("homeassistant.components.recorder")
    rec_mod.history = hist_mod

    orig_rec = sys.modules.get("homeassistant.components.recorder")
    orig_hist = sys.modules.get("homeassistant.components.recorder.history")
    sys.modules["homeassistant.components.recorder"] = rec_mod
    sys.modules["homeassistant.components.recorder.history"] = hist_mod
    try:
        hass = _make_hass({
            "sensor.load_kw": SimpleNamespace(
                state="0.5",
                attributes=MappingProxyType({"unit_of_measurement": "kW"}),
            )
        })
        recorder = MagicMock()

        async def _run_exec(fn, *args):
            return fn(*args)

        recorder.async_add_executor_job.side_effect = _run_exec
        means = asyncio.run(_fetch_and_aggregate_days(hass, recorder, "sensor.load_kw", [ts]))
        assert means[20] == [500.0]
    finally:
        if orig_rec is None:
            sys.modules.pop("homeassistant.components.recorder", None)
        else:
            sys.modules["homeassistant.components.recorder"] = orig_rec
        if orig_hist is None:
            sys.modules.pop("homeassistant.components.recorder.history", None)
        else:
            sys.modules["homeassistant.components.recorder.history"] = orig_hist


def test_forecasts_kw_scaling_no_double_scale_slot0() -> None:
    """Verify load_forecast & pv_forecast scale custom_entity kW vectors * 1000 without double-scaling slot 0."""
    now_dt = datetime(2026, 12, 2, 10, 0, 0)

    # Load forecast: kW vector + current_load_w already in Watts
    load_vec_kw = [0.5, 0.8, 1.2] * 16
    hass_load = _make_hass({
        "sensor.custom_load_kw": _state("0.5", "kW", extra_attrs={"list": load_vec_kw}),
    })
    load_fc, load_src = build_rolling_load_forecast(
        hass=hass_load,
        now_dt=now_dt,
        custom_entity="sensor.custom_load_kw",
        custom_attr="list",
        current_load_w=405.0,
        horizon_steps=48,
    )
    assert "Własny sensor" in load_src
    assert load_fc[0] == 405.0  # Slot 0 anchored to current_load_w, NOT 405000.0
    assert load_fc[1] == 800.0
    assert load_fc[2] == 1200.0

    # Load forecast sanity guard still rejects unrealistically tiny kW values (< 15 W after * 1000)
    hass_load_tiny = _make_hass({
        "sensor.tiny_load_kw": _state("0.001", "kW", extra_attrs={"list": [0.001, 0.002] * 24}),
    })
    tiny_fc, tiny_src = build_rolling_load_forecast(
        hass=hass_load_tiny,
        now_dt=now_dt,
        custom_entity="sensor.tiny_load_kw",
        custom_attr="list",
        horizon_steps=48,
        default_base_power=400.0,
    )
    assert "Własny sensor" not in tiny_src
    assert max(tiny_fc) > 200.0

    # PV forecast: kW custom_entity scales * 1000
    pv_vec_kw = [0.0, 1.5, 3.2] * 16
    hass_pv = _make_hass({
        "sensor.custom_pv_kw": _state("1.5", "kW", extra_attrs={"list": pv_vec_kw}),
    })
    pv_fc, pv_src = build_rolling_pv_forecast(
        hass=hass_pv,
        custom_entity="sensor.custom_pv_kw",
        custom_attr="list",
        now_dt=now_dt,
        horizon_steps=48,
    )
    assert pv_src == "Własny sensor"
    assert pv_fc[0] == 0.0
    assert pv_fc[1] == 1500.0
    assert pv_fc[2] == 3200.0


if __name__ == "__main__":
    test_power_units_helpers()
    test_contracts_kw_scaling_and_unit_rejections()
    test_coordinator_kw_power_import_guard_ledger_and_diagnostics()
    test_binary_sensor_pv_surplus_with_kw_sensors()
    test_load_observer_mapping_proxy_and_unit_precedence()
    test_forecasts_kw_scaling_no_double_scale_slot0()
    print("All power_units_kw tests passed!")

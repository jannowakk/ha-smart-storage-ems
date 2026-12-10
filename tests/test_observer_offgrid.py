"""Regression: observer_only_mode must never write to the inverter on off-grid events."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock

from custom_components.smart_storage_ems.const import (
    CONF_BINARY_SENSOR_OFFGRID,
    CONF_OBSERVER_ONLY_MODE,
)
from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator


def _make(observer: bool, grid_state: str = "on"):
    hass = MagicMock()
    states = {"binary_sensor.grid": MagicMock(state=grid_state)}  # "on" == off-grid (not inverted)
    hass.states.get = MagicMock(side_effect=lambda eid: states.get(eid))
    coord = SmartStorageCoordinator(
        hass,
        {CONF_BINARY_SENSOR_OFFGRID: "binary_sensor.grid", CONF_OBSERVER_ONLY_MODE: observer},
    )
    coord._notify_coordinator_update = MagicMock()
    coord.check_critical_contracts = MagicMock(return_value=True)
    coord.inverter = MagicMock()
    coord.inverter.async_on_offgrid = AsyncMock()
    return coord


def test_observer_mode_offgrid_enforce_plan_makes_no_inverter_writes():
    coord = _make(observer=True)
    asyncio.run(asyncio.wait_for(coord.async_enforce_plan(), timeout=2))
    coord.inverter.async_on_offgrid.assert_not_awaited()
    assert "Obserwator" in coord._last_ems_action
    assert "Off-Grid" in coord._last_ems_action


def test_normal_mode_offgrid_enforce_plan_calls_failsafe():
    coord = _make(observer=False)
    asyncio.run(asyncio.wait_for(coord.async_enforce_plan(), timeout=2))
    assert coord.inverter.async_on_offgrid.await_count == 1


def test_observer_mode_offgrid_listener_makes_no_inverter_writes():
    coord = _make(observer=True)
    asyncio.run(asyncio.wait_for(coord._async_on_offgrid_change(None), timeout=2))
    coord.inverter.async_on_offgrid.assert_not_awaited()
    assert coord._is_offgrid_emergency is False
    assert "Obserwator" in coord._last_ems_action


def test_normal_mode_offgrid_listener_calls_failsafe():
    coord = _make(observer=False)
    asyncio.run(asyncio.wait_for(coord._async_on_offgrid_change(None), timeout=2))
    assert coord.inverter.async_on_offgrid.await_count == 1
    assert coord._is_offgrid_emergency is True


def test_observer_mode_blocks_direct_executor_wrappers():
    coord = _make(observer=True, grid_state="off")
    coord.inverter.async_hold_battery = AsyncMock()
    coord.inverter.async_charge_battery = AsyncMock()
    coord.inverter.async_export_to_grid = AsyncMock()

    async def go():
        await coord.async_hold_battery()
        await coord.async_charge_battery(1000)
        await coord.async_export_to_grid(1000)

    asyncio.run(go())
    coord.inverter.async_hold_battery.assert_not_awaited()
    coord.inverter.async_charge_battery.assert_not_awaited()
    coord.inverter.async_export_to_grid.assert_not_awaited()


def test_observer_mode_import_guard_makes_no_inverter_writes():
    coord = _make(observer=True, grid_state="off")
    coord.inverter.async_self_consumption = AsyncMock()
    assert coord._evaluate_import_guard(5000.0, now_ts=1000.0) is False
    assert coord._evaluate_import_guard(5000.0, now_ts=2000.0) is False
    coord.inverter.async_self_consumption.assert_not_called()
    coord.hass.async_create_task.assert_not_called()


def test_inverter_hardware_gate_blocks_all_driver_writes_in_observer_mode():
    """Choke point: with observer_only_mode on a driver, NO hass.services.async_call ever happens."""
    import importlib
    import inspect

    from custom_components.smart_storage_ems.inverters.base import BaseInverter

    names = ("deye", "foxess", "generic", "goodwe", "hoymiles", "sofar", "solax")
    checked = 0
    for mod_name in names:
        mod = importlib.import_module(f"custom_components.smart_storage_ems.inverters.{mod_name}")
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls is BaseInverter or not issubclass(cls, BaseInverter) or cls.__module__ != mod.__name__:
                continue
            hass = MagicMock()
            hass.services.async_call = AsyncMock()
            inv = cls(hass, {})
            inv.set_observer_only_mode(True)
            assert inv.observer_only_mode is True

            async def hammer():
                await inv.async_on_offgrid()
                await inv.async_hold_battery()
                await inv.async_self_consumption()
                await inv.async_charge_battery(2000)
                await inv.async_export_to_grid(2000)
                await inv.async_ensure_export_limit(10000)
                if hasattr(inv, "async_apply_standby_prevention"):
                    await inv.async_apply_standby_prevention()
                for helper in ("_safe_set_number", "_safe_select_option", "_async_set_number", "_async_set_switch", "_async_set_select"):
                    fn = getattr(inv, helper, None)
                    if fn is None:
                        continue
                    nparams = len([p for p in inspect.signature(fn).parameters.values() if p.default is p.empty])
                    await fn(*["number.x", 1.0, ["a"]][:nparams])

            asyncio.run(hammer())
            assert hass.services.async_call.call_count == 0, f"{cls.__name__} wrote in observer mode"
            assert inv.write_count == 0, f"{cls.__name__} incremented write counter in observer mode"

            # Direct check of the single choke-point helper
            called = asyncio.run(
                inv._call_inverter_service("switch", "turn_off", {"entity_id": "switch.test"})
            )
            assert called is False, f"{cls.__name__}._call_inverter_service did not block in observer mode"
            assert hass.services.async_call.call_count == 0
            checked += 1
    assert checked >= 7, f"expected all 7 drivers to be checked, got {checked}"

    # Static architectural guard: no inverter driver outside base.py may call services.async_call directly
    import pathlib

    inverters_dir = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "smart_storage_ems" / "inverters"
    for py_file in inverters_dir.glob("*.py"):
        if py_file.name == "base.py":
            continue
        src = py_file.read_text(encoding="utf-8")
        assert "services.async_call" not in src, (
            f"{py_file.name} calls hass.services.async_call directly; use self._call_inverter_service() instead"
        )

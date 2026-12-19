"""Unit tests for factual Energy Ledger with hourly netting and restart persistence."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
import sys
import types
from unittest.mock import MagicMock

if "homeassistant" not in sys.modules:
    ha = types.ModuleType("homeassistant")
    sys.modules["homeassistant"] = ha
    for mod_name in (
        "homeassistant.core",
        "homeassistant.const",
        "homeassistant.config_entries",
        "homeassistant.helpers",
        "homeassistant.helpers.storage",
        "homeassistant.helpers.event",
        "homeassistant.helpers.update_coordinator",
        "homeassistant.helpers.aiohttp_client",
        "homeassistant.util",
        "homeassistant.util.dt",
    ):
        if mod_name not in sys.modules:
            sys.modules[mod_name] = types.ModuleType(mod_name)

    sys.modules["homeassistant.core"].HomeAssistant = object
    sys.modules["homeassistant.core"].callback = lambda f: f
    sys.modules["homeassistant.const"].EVENT_HOMEASSISTANT_STOP = "homeassistant_stop"

    class _FakeStore:
        _memory: dict[str, dict] = {}

        def __init__(self, _hass, _version, key):
            self._key = key

        async def async_load(self):
            return self._memory.get(self._key)

        async def async_save(self, data):
            self._memory[self._key] = dict(data)

    sys.modules["homeassistant.helpers.storage"].Store = _FakeStore
    sys.modules["homeassistant.util.dt"].now = lambda: datetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc)
    sys.modules["homeassistant.util.dt"].as_local = lambda dt: dt
    sys.modules["homeassistant.util.dt"].parse_datetime = datetime.fromisoformat

from custom_components.smart_storage_ems.energy_ledger import (
    EnergyLedgerEngine,
    EnergyLedgerSample,
)


class _InMemoryStore:
    def __init__(self, initial=None):
        self.saved = dict(initial) if isinstance(initial, dict) else None

    async def async_load(self):
        return dict(self.saved) if isinstance(self.saved, dict) else None

    async def async_save(self, payload):
        self.saved = dict(payload)


def _make_engine(hourly_netting: bool = True, store: _InMemoryStore | None = None) -> EnergyLedgerEngine:
    eng = EnergyLedgerEngine(
        hass=MagicMock(),
        entry_id="test_energy_ledger",
        battery_capacity_kwh=10.0,
        hourly_netting=hourly_netting,
        save_interval_s=300.0,
    )
    eng._store = store if store is not None else _InMemoryStore()
    return eng


def test_hourly_netting_cancels_intrahour_import_and_export() -> None:
    """In Polish net-billing (1h), 2 kWh import + 2 kWh export in same hour nets to 0 PLN."""
    eng = _make_engine(hourly_netting=True)
    t0 = datetime(2026, 12, 16, 10, 15, tzinfo=timezone.utc)
    t1 = datetime(2026, 12, 16, 10, 45, tzinfo=timezone.utc)

    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t0,
                dt_h=0.5,
                grid_import_kw=4.0,
                grid_export_kw=0.0,
                battery_discharge_kw=0.0,
                buy_price=1.40,
                sell_price=0.30,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t1,
                dt_h=0.5,
                grid_import_kw=0.0,
                grid_export_kw=4.0,
                battery_discharge_kw=0.0,
                buy_price=1.40,
                sell_price=0.30,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )

    snap = eng.snapshot()
    assert abs(snap["import_kwh_month"]) < 1e-6, f"Expected 0 netted import, got {snap['import_kwh_month']}"
    assert abs(snap["export_kwh_month"]) < 1e-6, f"Expected 0 netted export, got {snap['export_kwh_month']}"
    assert abs(snap["net_cost_month"]) < 1e-6, f"Expected 0 PLN netted cost, got {snap['net_cost_month']}"


def test_raw_mode_without_hourly_netting_keeps_import_and_export_separate() -> None:
    """With hourly_netting=False, import and export in same hour are billed separately."""
    eng = _make_engine(hourly_netting=False)
    t0 = datetime(2026, 12, 16, 10, 15, tzinfo=timezone.utc)
    t1 = datetime(2026, 12, 16, 10, 45, tzinfo=timezone.utc)

    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t0,
                dt_h=0.5,
                grid_import_kw=4.0,
                grid_export_kw=0.0,
                battery_discharge_kw=0.0,
                buy_price=1.40,
                sell_price=0.30,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t1,
                dt_h=0.5,
                grid_import_kw=0.0,
                grid_export_kw=4.0,
                battery_discharge_kw=0.0,
                buy_price=1.40,
                sell_price=0.30,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )

    snap = eng.snapshot()
    assert abs(snap["import_kwh_month"] - 2.0) < 1e-6
    assert abs(snap["export_kwh_month"] - 2.0) < 1e-6
    assert abs(snap["import_cost_month"] - 2.80) < 1e-4
    assert abs(snap["export_revenue_month"] - 0.60) < 1e-4
    assert abs(snap["net_cost_month"] - 2.20) < 1e-4


def test_restart_persistence_preserves_exact_snapshot_without_jump() -> None:
    """Shutdown + reload in the middle of an hour must produce identical snapshot."""
    shared_store = _InMemoryStore()
    eng1 = _make_engine(hourly_netting=True, store=shared_store)
    t0 = datetime(2026, 12, 16, 10, 10, tzinfo=timezone.utc)

    asyncio.run(
        eng1.async_record_tick(
            EnergyLedgerSample(
                ts=t0,
                dt_h=0.5,
                grid_import_kw=3.0,
                grid_export_kw=0.0,
                battery_discharge_kw=2.0,
                buy_price=0.90,
                sell_price=0.30,
                is_cheap_zone=True,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    snap_before = eng1.snapshot()
    asyncio.run(eng1.async_shutdown())

    eng2 = _make_engine(hourly_netting=True, store=shared_store)
    asyncio.run(eng2.async_load())
    snap_after = eng2.snapshot()

    assert snap_before == snap_after, f"Snapshot jumped on restart: {snap_before} != {snap_after}"


def test_weighted_buy_price_cheap_share_and_cycles_across_hours() -> None:
    """Verify weighted buy price, cheap import share, tariff avg, and EFC across 2 hours."""
    eng = _make_engine(hourly_netting=True)
    h1 = datetime(2026, 12, 16, 22, 30, tzinfo=timezone.utc)
    h2 = datetime(2026, 12, 16, 23, 30, tzinfo=timezone.utc)

    # Hour 1 (cheap): 4 kWh @ 0.80 PLN/kWh, 0 battery discharge
    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=h1,
                dt_h=1.0,
                grid_import_kw=4.0,
                grid_export_kw=0.0,
                battery_discharge_kw=0.0,
                buy_price=0.80,
                sell_price=0.20,
                is_cheap_zone=True,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    # Hour 2 (peak): 1 kWh @ 1.60 PLN/kWh, 5 kWh battery discharge (0.5 EFC on 10 kWh battery)
    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=h2,
                dt_h=1.0,
                grid_import_kw=1.0,
                grid_export_kw=0.0,
                battery_discharge_kw=5.0,
                buy_price=1.60,
                sell_price=0.40,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )

    snap = eng.snapshot()
    # Total import: 5 kWh, total cost: 4*0.80 + 1*1.60 = 4.80 PLN -> avg 0.96 PLN/kWh
    assert abs(snap["import_kwh_month"] - 5.0) < 1e-6
    assert abs(snap["import_cost_month"] - 4.80) < 1e-4
    assert abs(snap["avg_buy_price_month"] - 0.96) < 1e-4
    assert abs(snap["tariff_avg_buy_price_month"] - 1.20) < 1e-4
    assert abs(snap["cheap_import_share_month"] - 80.0) < 1e-2
    assert abs(snap["battery_cycles_month"] - 0.5) < 1e-3


def test_offgrid_and_waiting_prices_excluded_from_accounting() -> None:
    """Off-grid and waiting_prices ticks must not pollute energy or cost accumulators."""
    eng = _make_engine(hourly_netting=True)
    t0 = datetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc)

    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t0,
                dt_h=0.5,
                grid_import_kw=5.0,
                grid_export_kw=0.0,
                battery_discharge_kw=1.0,
                buy_price=0.0,
                sell_price=0.0,
                is_cheap_zone=False,
                grid_connected=True,
                quality_status="waiting_prices",
            )
        )
    )
    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t0 + timedelta(minutes=30),
                dt_h=0.5,
                grid_import_kw=5.0,
                grid_export_kw=0.0,
                battery_discharge_kw=1.0,
                buy_price=1.20,
                sell_price=0.30,
                is_cheap_zone=False,
                grid_connected=False,
                quality_status="valid",
            )
        )
    )

    snap = eng.snapshot()
    assert snap["valid_intervals"] == 0
    assert snap["missing_intervals"] == 2
    assert snap["offgrid_intervals"] == 1
    assert snap["net_cost_month"] == 0.0
    assert snap["import_kwh_month"] == 0.0


def test_day_and_month_rollover_resets_counters() -> None:
    """Day rollover resets today; month rollover resets month."""
    eng = _make_engine(hourly_netting=True)
    t_dec = datetime(2026, 12, 31, 23, 30, tzinfo=timezone.utc)
    t_jan = datetime(2027, 1, 1, 0, 30, tzinfo=timezone.utc)

    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t_dec,
                dt_h=1.0,
                grid_import_kw=2.0,
                grid_export_kw=0.0,
                battery_discharge_kw=0.0,
                buy_price=1.00,
                sell_price=0.30,
                is_cheap_zone=True,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    assert abs(eng.snapshot()["net_cost_month"] - 2.0) < 1e-4

    asyncio.run(
        eng.async_record_tick(
            EnergyLedgerSample(
                ts=t_jan,
                dt_h=1.0,
                grid_import_kw=1.0,
                grid_export_kw=0.0,
                battery_discharge_kw=0.0,
                buy_price=0.50,
                sell_price=0.20,
                is_cheap_zone=True,
                grid_connected=True,
                quality_status="valid",
            )
        )
    )
    snap = eng.snapshot()
    assert abs(snap["net_cost_today"] - 0.50) < 1e-4
    assert abs(snap["net_cost_month"] - 0.50) < 1e-4

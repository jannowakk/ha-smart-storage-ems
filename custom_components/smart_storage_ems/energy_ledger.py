"""Energy Ledger engine: factual hourly-netted energy accounting without counterfactuals."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class EnergyLedgerSample:
    """Single factual measurement interval for Energy Ledger."""

    ts: datetime
    dt_h: float
    grid_import_kw: float
    grid_export_kw: float
    battery_discharge_kw: float
    buy_price: float
    sell_price: float
    is_cheap_zone: bool
    grid_connected: bool
    quality_status: str


class EnergyLedgerEngine:
    """Factual meter-based energy & tariff efficiency ledger with hourly netting."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        battery_capacity_kwh: float,
        hourly_netting: bool = True,
        save_interval_s: float = 300.0,
    ) -> None:
        self.hass = hass
        self.entry_id = entry_id
        self.battery_capacity_kwh = max(1.0, float(battery_capacity_kwh))
        self.hourly_netting = bool(hourly_netting)
        self.save_interval_s = max(30.0, float(save_interval_s))

        self._store = Store(hass, 1, f"{DOMAIN}_energy_ledger_{entry_id}")
        self._lock = False
        self._last_save_ts: datetime | None = None
        self._dirty = False

        self._last_ts: datetime | None = None
        self._started_at: str | None = None
        self._month_started_at: str | None = None
        self._current_day: str | None = None
        self._current_month: str | None = None
        self._current_hour: str | None = None

        # Open clock-hour accumulator (HH:00-HH:59 local time) for hourly netting
        self._hour_import_kwh = 0.0
        self._hour_export_kwh = 0.0
        self._hour_batt_dis_kwh = 0.0
        self._hour_buy_price: float | None = None
        self._hour_sell_price: float | None = None
        self._hour_is_cheap = False
        self._hour_has_valid = False

        # Settled daily accumulators
        self._import_kwh_day = 0.0
        self._export_kwh_day = 0.0
        self._import_cost_day = 0.0
        self._export_revenue_day = 0.0
        self._cheap_import_kwh_day = 0.0
        self._peak_import_kwh_day = 0.0
        self._batt_discharge_kwh_day = 0.0
        self._tariff_price_sum_day = 0.0
        self._rce_price_sum_day = 0.0
        self._settled_hours_day = 0

        # Settled monthly accumulators
        self._import_kwh_month = 0.0
        self._export_kwh_month = 0.0
        self._import_cost_month = 0.0
        self._export_revenue_month = 0.0
        self._cheap_import_kwh_month = 0.0
        self._peak_import_kwh_month = 0.0
        self._batt_discharge_kwh_month = 0.0
        self._tariff_price_sum_month = 0.0
        self._rce_price_sum_month = 0.0
        self._settled_hours_month = 0

        # Data quality / coverage telemetry
        self._coverage_total_h = 0.0
        self._coverage_valid_h = 0.0
        self._valid_intervals = 0
        self._missing_intervals = 0
        self._offgrid_intervals = 0
        self._month_started_at = None
        self._low_confidence = True

        self._mode = "active"
        self._last_quality_status = "waiting_data"

    async def async_load(self) -> None:
        """Load persisted ledger snapshot including open-hour buffer."""
        try:
            data = await self._store.async_load()
            if not isinstance(data, dict):
                return

            self._current_day = data.get("current_day")
            self._current_month = data.get("current_month")
            self._current_hour = data.get("current_hour")

            float_fields = (
                ("hour_import_kwh", "_hour_import_kwh"),
                ("hour_export_kwh", "_hour_export_kwh"),
                ("hour_batt_dis_kwh", "_hour_batt_dis_kwh"),
                ("import_kwh_day", "_import_kwh_day"),
                ("export_kwh_day", "_export_kwh_day"),
                ("import_cost_day", "_import_cost_day"),
                ("export_revenue_day", "_export_revenue_day"),
                ("cheap_import_kwh_day", "_cheap_import_kwh_day"),
                ("peak_import_kwh_day", "_peak_import_kwh_day"),
                ("batt_discharge_kwh_day", "_batt_discharge_kwh_day"),
                ("tariff_price_sum_day", "_tariff_price_sum_day"),
                ("rce_price_sum_day", "_rce_price_sum_day"),
                ("import_kwh_month", "_import_kwh_month"),
                ("export_kwh_month", "_export_kwh_month"),
                ("import_cost_month", "_import_cost_month"),
                ("export_revenue_month", "_export_revenue_month"),
                ("cheap_import_kwh_month", "_cheap_import_kwh_month"),
                ("peak_import_kwh_month", "_peak_import_kwh_month"),
                ("batt_discharge_kwh_month", "_batt_discharge_kwh_month"),
                ("tariff_price_sum_month", "_tariff_price_sum_month"),
                ("rce_price_sum_month", "_rce_price_sum_month"),
                ("coverage_total_h", "_coverage_total_h"),
                ("coverage_valid_h", "_coverage_valid_h"),
            )
            for key, attr in float_fields:
                if key in data and data[key] is not None:
                    setattr(self, attr, float(data[key]))

            if data.get("hour_buy_price") is not None:
                self._hour_buy_price = float(data["hour_buy_price"])
            if data.get("hour_sell_price") is not None:
                self._hour_sell_price = float(data["hour_sell_price"])
            self._hour_is_cheap = bool(data.get("hour_is_cheap", False))
            self._hour_has_valid = bool(data.get("hour_has_valid", False))

            self._settled_hours_day = int(data.get("settled_hours_day", 0))
            self._settled_hours_month = int(data.get("settled_hours_month", 0))
            self._valid_intervals = int(data.get("valid_intervals", 0))
            self._missing_intervals = int(data.get("missing_intervals", 0))
            self._offgrid_intervals = int(data.get("offgrid_intervals", 0))
            self._low_confidence = bool(data.get("low_confidence", True))
            self._mode = str(data.get("mode", self._mode))
            self._last_quality_status = str(data.get("last_quality_status", self._last_quality_status))

            last_ts = data.get("last_ts")
            if isinstance(last_ts, str):
                parsed = dt_util.parse_datetime(last_ts)
                if parsed is not None:
                    self._last_ts = parsed

            if isinstance(data.get("started_at"), str):
                self._started_at = data["started_at"]
            if isinstance(data.get("month_started_at"), str):
                self._month_started_at = data["month_started_at"]

            if self._month_started_at is None and self._last_ts is not None and self._coverage_total_h > 0.0:
                est_start = dt_util.as_local(
                    self._last_ts - timedelta(hours=self._coverage_total_h)
                ).isoformat()
                self._month_started_at = est_start
                if self._started_at is None:
                    self._started_at = est_start
                self._dirty = True
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Energy Ledger: load failed (%s)", err)

    async def async_shutdown(self) -> None:
        """Persist state immediately on HA stop or integration unload."""
        await self._async_save(force=True)

    def set_mode(self, observer_enabled: bool) -> None:
        """Update operation mode badge."""
        self._mode = "observer" if observer_enabled else "active"

    async def async_record_tick(self, sample: EnergyLedgerSample) -> bool:
        """Record one factual accounting tick. Returns True when state changed."""
        if self._lock:
            return False
        self._lock = True
        try:
            return await self._async_record_tick_locked(sample)
        finally:
            self._lock = False

    async def _async_record_tick_locked(self, sample: EnergyLedgerSample) -> bool:
        if sample.dt_h <= 0.0:
            return False

        local_ts = dt_util.as_local(sample.ts)
        day_key = local_ts.strftime("%Y-%m-%d")
        month_key = local_ts.strftime("%Y-%m")
        hour_key = local_ts.strftime("%Y-%m-%d %H")

        hour_rolled = False
        if self._current_hour is None:
            self._current_hour = hour_key
            self._current_day = day_key
            self._current_month = month_key
        elif self._current_hour != hour_key:
            self._settle_open_hour()
            self._current_hour = hour_key
            hour_rolled = True

        if self._current_day is not None and self._current_day != day_key:
            self._reset_day()
            self._current_day = day_key
        if self._current_month is not None and self._current_month != month_key:
            self._reset_month()
            self._current_month = month_key
            self._month_started_at = local_ts.isoformat()

        if self._started_at is None:
            self._started_at = local_ts.isoformat()
        if self._month_started_at is None:
            self._month_started_at = local_ts.isoformat()

        self._last_quality_status = sample.quality_status
        self._coverage_total_h += sample.dt_h

        if not sample.grid_connected:
            self._offgrid_intervals += 1
            self._missing_intervals += 1
            self._last_quality_status = "off_grid"
            self._last_ts = sample.ts
            self._recompute_confidence()
            self._dirty = True
            await self._async_save(force=hour_rolled)
            return True

        if sample.quality_status in ("missing_inputs", "stale_inputs", "waiting_prices"):
            self._missing_intervals += 1
            self._last_ts = sample.ts
            self._recompute_confidence()
            self._dirty = True
            await self._async_save(force=hour_rolled)
            return True

        self._coverage_valid_h += sample.dt_h
        self._valid_intervals += 1

        self._hour_import_kwh += max(0.0, sample.grid_import_kw) * sample.dt_h
        self._hour_export_kwh += max(0.0, sample.grid_export_kw) * sample.dt_h
        self._hour_batt_dis_kwh += max(0.0, sample.battery_discharge_kw) * sample.dt_h
        self._hour_buy_price = float(sample.buy_price)
        self._hour_sell_price = float(sample.sell_price)
        self._hour_is_cheap = bool(sample.is_cheap_zone)
        self._hour_has_valid = True

        self._last_ts = sample.ts
        self._recompute_confidence()
        self._dirty = True

        await self._async_save(force=hour_rolled)
        return True

    def _compute_open_hour_values(self) -> tuple[float, float, float, float, float, float, float]:
        """Compute live (import_kwh, export_kwh, import_cost, export_rev, cheap_imp, peak_imp, batt_dis)."""
        if not self._hour_has_valid or self._hour_buy_price is None:
            return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

        buy_p = float(self._hour_buy_price)
        sell_p = float(self._hour_sell_price) if self._hour_sell_price is not None else 0.0

        if self.hourly_netting:
            net = self._hour_import_kwh - self._hour_export_kwh
            imp = max(0.0, net)
            exp = max(0.0, -net)
        else:
            imp = max(0.0, self._hour_import_kwh)
            exp = max(0.0, self._hour_export_kwh)

        imp_cost = imp * buy_p
        exp_rev = exp * max(0.0, sell_p)
        cheap_imp = imp if self._hour_is_cheap else 0.0
        peak_imp = 0.0 if self._hour_is_cheap else imp
        return imp, exp, imp_cost, exp_rev, cheap_imp, peak_imp, max(0.0, self._hour_batt_dis_kwh)

    def _settle_open_hour(self) -> None:
        """Finalize open clock-hour into daily and monthly accumulators."""
        if not self._hour_has_valid or self._hour_buy_price is None:
            self._clear_open_hour()
            return

        imp, exp, imp_cost, exp_rev, cheap_imp, peak_imp, batt_dis = self._compute_open_hour_values()
        buy_p = float(self._hour_buy_price)
        sell_p = float(self._hour_sell_price) if self._hour_sell_price is not None else 0.0

        self._import_kwh_day += imp
        self._export_kwh_day += exp
        self._import_cost_day += imp_cost
        self._export_revenue_day += exp_rev
        self._cheap_import_kwh_day += cheap_imp
        self._peak_import_kwh_day += peak_imp
        self._batt_discharge_kwh_day += batt_dis
        self._tariff_price_sum_day += buy_p
        self._rce_price_sum_day += sell_p
        self._settled_hours_day += 1

        self._import_kwh_month += imp
        self._export_kwh_month += exp
        self._import_cost_month += imp_cost
        self._export_revenue_month += exp_rev
        self._cheap_import_kwh_month += cheap_imp
        self._peak_import_kwh_month += peak_imp
        self._batt_discharge_kwh_month += batt_dis
        self._tariff_price_sum_month += buy_p
        self._rce_price_sum_month += sell_p
        self._settled_hours_month += 1

        self._clear_open_hour()

    def _clear_open_hour(self) -> None:
        self._hour_import_kwh = 0.0
        self._hour_export_kwh = 0.0
        self._hour_batt_dis_kwh = 0.0
        self._hour_buy_price = None
        self._hour_sell_price = None
        self._hour_is_cheap = False
        self._hour_has_valid = False

    def _reset_day(self) -> None:
        self._import_kwh_day = 0.0
        self._export_kwh_day = 0.0
        self._import_cost_day = 0.0
        self._export_revenue_day = 0.0
        self._cheap_import_kwh_day = 0.0
        self._peak_import_kwh_day = 0.0
        self._batt_discharge_kwh_day = 0.0
        self._tariff_price_sum_day = 0.0
        self._rce_price_sum_day = 0.0
        self._settled_hours_day = 0

    def _reset_month(self) -> None:
        self._import_kwh_month = 0.0
        self._export_kwh_month = 0.0
        self._import_cost_month = 0.0
        self._export_revenue_month = 0.0
        self._cheap_import_kwh_month = 0.0
        self._peak_import_kwh_month = 0.0
        self._batt_discharge_kwh_month = 0.0
        self._tariff_price_sum_month = 0.0
        self._rce_price_sum_month = 0.0
        self._settled_hours_month = 0
        self._coverage_total_h = 0.0
        self._coverage_valid_h = 0.0
        self._valid_intervals = 0
        self._missing_intervals = 0
        self._offgrid_intervals = 0
        self._month_started_at = None

    def _recompute_confidence(self) -> None:
        if self._coverage_total_h <= 0.0:
            self._low_confidence = True
            return
        self._low_confidence = (self._coverage_valid_h / self._coverage_total_h) < 0.90

    async def _async_save(self, force: bool) -> None:
        if not force and not self._dirty:
            return
        now = dt_util.now()
        if not force and self._last_save_ts is not None:
            if (now - self._last_save_ts).total_seconds() < self.save_interval_s:
                return

        payload = {
            "schema_version": 1,
            "current_day": self._current_day,
            "current_month": self._current_month,
            "current_hour": self._current_hour,
            "last_ts": self._last_ts.isoformat() if self._last_ts else None,
            "started_at": self._started_at,
            "month_started_at": self._month_started_at,
            "hour_import_kwh": self._hour_import_kwh,
            "hour_export_kwh": self._hour_export_kwh,
            "hour_batt_dis_kwh": self._hour_batt_dis_kwh,
            "hour_buy_price": self._hour_buy_price,
            "hour_sell_price": self._hour_sell_price,
            "hour_is_cheap": self._hour_is_cheap,
            "hour_has_valid": self._hour_has_valid,
            "import_kwh_day": self._import_kwh_day,
            "export_kwh_day": self._export_kwh_day,
            "import_cost_day": self._import_cost_day,
            "export_revenue_day": self._export_revenue_day,
            "cheap_import_kwh_day": self._cheap_import_kwh_day,
            "peak_import_kwh_day": self._peak_import_kwh_day,
            "batt_discharge_kwh_day": self._batt_discharge_kwh_day,
            "tariff_price_sum_day": self._tariff_price_sum_day,
            "rce_price_sum_day": self._rce_price_sum_day,
            "settled_hours_day": self._settled_hours_day,
            "import_kwh_month": self._import_kwh_month,
            "export_kwh_month": self._export_kwh_month,
            "import_cost_month": self._import_cost_month,
            "export_revenue_month": self._export_revenue_month,
            "cheap_import_kwh_month": self._cheap_import_kwh_month,
            "peak_import_kwh_month": self._peak_import_kwh_month,
            "batt_discharge_kwh_month": self._batt_discharge_kwh_month,
            "tariff_price_sum_month": self._tariff_price_sum_month,
            "rce_price_sum_month": self._rce_price_sum_month,
            "settled_hours_month": self._settled_hours_month,
            "coverage_total_h": self._coverage_total_h,
            "coverage_valid_h": self._coverage_valid_h,
            "valid_intervals": self._valid_intervals,
            "missing_intervals": self._missing_intervals,
            "offgrid_intervals": self._offgrid_intervals,
            "low_confidence": self._low_confidence,
            "mode": self._mode,
            "last_quality_status": self._last_quality_status,
        }
        try:
            await self._store.async_save(payload)
            self._last_save_ts = now
            self._dirty = False
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Energy Ledger: save failed (%s)", err)

    def snapshot(self) -> dict[str, Any]:
        """Return live factual metrics (settled hours + open clock-hour preview)."""
        o_imp, o_exp, o_imp_cost, o_exp_rev, o_cheap, o_peak, o_batt_dis = self._compute_open_hour_values()

        imp_kwh_day = self._import_kwh_day + o_imp
        exp_kwh_day = self._export_kwh_day + o_exp
        imp_cost_day = self._import_cost_day + o_imp_cost
        exp_rev_day = self._export_revenue_day + o_exp_rev
        net_cost_day = imp_cost_day - exp_rev_day

        imp_kwh_month = self._import_kwh_month + o_imp
        exp_kwh_month = self._export_kwh_month + o_exp
        imp_cost_month = self._import_cost_month + o_imp_cost
        exp_rev_month = self._export_revenue_month + o_exp_rev
        net_cost_month = imp_cost_month - exp_rev_month

        cheap_imp_month = self._cheap_import_kwh_month + o_cheap
        peak_imp_month = self._peak_import_kwh_month + o_peak
        batt_dis_month = self._batt_discharge_kwh_month + o_batt_dis

        avg_buy_month = (imp_cost_month / imp_kwh_month) if imp_kwh_month > 0.001 else 0.0
        avg_sell_month = (exp_rev_month / exp_kwh_month) if exp_kwh_month > 0.001 else 0.0
        cheap_share_month = (cheap_imp_month / imp_kwh_month * 100.0) if imp_kwh_month > 0.001 else 0.0
        cycles_month = batt_dis_month / self.battery_capacity_kwh

        hours_m = self._settled_hours_month + (1 if self._hour_has_valid and self._hour_buy_price is not None else 0)
        tariff_sum_m = self._tariff_price_sum_month + (
            float(self._hour_buy_price) if self._hour_has_valid and self._hour_buy_price is not None else 0.0
        )
        tariff_avg_month = (tariff_sum_m / hours_m) if hours_m > 0 else 0.0

        coverage_ratio = (
            self._coverage_valid_h / self._coverage_total_h if self._coverage_total_h > 0.0 else 0.0
        )

        return {
            "mode": self._mode,
            "hourly_netting": self.hourly_netting,
            "started_at": self._started_at,
            "month_started_at": self._month_started_at,
            "quality_status": self._last_quality_status,
            "coverage_ratio": round(coverage_ratio, 4),
            "low_confidence": self._low_confidence,
            "valid_intervals": self._valid_intervals,
            "missing_intervals": self._missing_intervals,
            "offgrid_intervals": self._offgrid_intervals,
            "net_cost_today": round(net_cost_day, 4),
            "net_cost_month": round(net_cost_month, 4),
            "import_cost_today": round(imp_cost_day, 4),
            "import_cost_month": round(imp_cost_month, 4),
            "export_revenue_today": round(exp_rev_day, 4),
            "export_revenue_month": round(exp_rev_month, 4),
            "import_kwh_today": round(imp_kwh_day, 3),
            "import_kwh_month": round(imp_kwh_month, 3),
            "export_kwh_today": round(exp_kwh_day, 3),
            "export_kwh_month": round(exp_kwh_month, 3),
            "cheap_import_kwh_month": round(cheap_imp_month, 3),
            "peak_import_kwh_month": round(peak_imp_month, 3),
            "avg_buy_price_month": round(avg_buy_month, 4),
            "tariff_avg_buy_price_month": round(tariff_avg_month, 4),
            "avg_sell_price_month": round(avg_sell_month, 4),
            "cheap_import_share_month": round(cheap_share_month, 2),
            "battery_cycles_month": round(cycles_month, 3),
        }

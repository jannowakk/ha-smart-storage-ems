"""Base Hardware Abstraction Layer (HAL) for Hybrid Inverters."""

import functools
import inspect
from abc import ABC, abstractmethod
from typing import Any
from homeassistant.core import HomeAssistant

# Driver coroutine methods that may touch inverter registers/entities. In observer-only mode
# every one of them is a hard no-op (single choke point enforced for ALL drivers).
_WRITE_METHOD_PREFIXES = ("async_", "_async_set", "_safe_set", "_safe_select", "_safe_call", "_safe_press")


def _observer_gate(func: Any) -> Any:
    """Wrap a driver coroutine so it does nothing (no service call, no write counter) in observer mode."""
    returns_bool = "bool" in str(inspect.signature(func).return_annotation)

    @functools.wraps(func)
    async def wrapper(self: "BaseInverter", *args: Any, **kwargs: Any) -> Any:
        if getattr(self, "observer_only_mode", False):
            return False if returns_bool else None
        return await func(self, *args, **kwargs)

    wrapper._observer_gated = True  # type: ignore[attr-defined]
    return wrapper


class BaseInverter(ABC):
    """Abstract base class for hybrid inverter hardware drivers."""

    # Hard hardware gate: when True, no driver write method performs any service call.
    observer_only_mode: bool = False

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        for name, attr in list(cls.__dict__.items()):
            if (
                name.startswith(_WRITE_METHOD_PREFIXES)
                and inspect.iscoroutinefunction(attr)
                and not getattr(attr, "_observer_gated", False)
            ):
                setattr(cls, name, _observer_gate(attr))

    def set_observer_only_mode(self, enabled: bool) -> None:
        """Enable/disable the hardware-level observer gate (no writes while enabled)."""
        self.observer_only_mode = bool(enabled)

    async def _call_inverter_service(
        self,
        domain: str,
        service: str,
        service_data: dict[str, Any],
        blocking: bool = True,
    ) -> bool:
        """Single choke point for all HA service calls touching inverter entities.

        Returns True if the service call was executed, False if blocked by observer mode.
        """
        if getattr(self, "observer_only_mode", False):
            return False
        await self.hass.services.async_call(
            domain, service, service_data, blocking=blocking
        )
        return True

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize the inverter driver."""
        self.hass = hass
        self.config = config
        self.write_count: int = 0
        self.total_write_offset: int = 0
        self.last_write_entity: str | None = None
        self.last_write_value: Any = None
        self.last_write_time: str | None = None
        self.writes_by_entity: dict[str, int] = {}
        self.writes_log: list[dict[str, Any]] = []
        self.dynamic_min_soc_pct: float | None = None
        self.tracking_since: str | None = None
        self.today_key: str | None = None
        self.writes_today: int = 0
        self.monthly_writes: dict[str, int] = {}
        self._on_write_callback: Any = None

    def set_dynamic_min_soc(self, min_soc: float) -> None:
        """Update active dynamic minimum SoC floor (accepts 0..1 fraction or 0..100%)."""
        try:
            val = float(min_soc)
            pct = val * 100.0 if val <= 1.0 else val
            self.dynamic_min_soc_pct = round(max(0.0, min(100.0, pct)), 1)
        except (ValueError, TypeError):
            pass

    @property
    def session_write_count(self) -> int:
        """Return number of writes during current HA session."""
        return self.write_count

    @property
    def total_write_count(self) -> int:
        """Return cumulative lifetime writes across HA restarts."""
        return self.total_write_offset + self.write_count

    def restore_write_stats(self, total_count: int = 0, data: dict[str, Any] | None = None) -> None:
        """Restore persistent EEPROM write statistics from HA Store / RestoreEntity."""
        from datetime import date

        today_str = date.today().isoformat()
        data = data if isinstance(data, dict) else {}

        try:
            restored_total = max(0, int(float(total_count or 0)))
        except (ValueError, TypeError):
            restored_total = 0
        if restored_total > 0 and self.total_write_offset == 0:
            self.total_write_offset = restored_total

        since = data.get("tracking_since")
        if isinstance(since, str) and len(since) >= 10:
            self.tracking_since = since[:10]
        elif self.tracking_since is None:
            self.tracking_since = today_str

        raw_monthly = data.get("monthly_writes")
        if isinstance(raw_monthly, dict):
            merged: dict[str, int] = {}
            for k, v in raw_monthly.items():
                if isinstance(k, str) and len(k) == 7:
                    try:
                        merged[k] = max(0, int(v))
                    except (ValueError, TypeError):
                        pass
            for k, v in self.monthly_writes.items():
                merged[k] = merged.get(k, 0) + v
            keys = sorted(merged.keys())[-24:]
            self.monthly_writes = {k: merged[k] for k in keys}

        saved_today_key = data.get("today_key")
        if saved_today_key == today_str:
            try:
                saved_today_cnt = max(0, int(data.get("writes_today", 0)))
            except (ValueError, TypeError):
                saved_today_cnt = 0
            if self.today_key == today_str:
                self.writes_today += saved_today_cnt
            else:
                self.today_key = today_str
                self.writes_today = saved_today_cnt
        elif self.today_key is None:
            self.today_key = today_str
            self.writes_today = 0

        raw_by_ent = data.get("writes_by_entity") or data.get("zapisy_wedlug_encji")
        if isinstance(raw_by_ent, dict):
            merged_ent: dict[str, int] = {}
            for k, v in raw_by_ent.items():
                if isinstance(k, str):
                    try:
                        merged_ent[k] = max(0, int(v))
                    except (ValueError, TypeError):
                        pass
            for k, v in self.writes_by_entity.items():
                merged_ent[k] = merged_ent.get(k, 0) + v
            self.writes_by_entity = merged_ent

        if self.last_write_entity is None:
            self.last_write_entity = data.get("last_write_entity") or data.get("ostatni_zapis_encja")
        if self.last_write_value is None:
            val = data.get("last_write_value")
            if val is None:
                val = data.get("ostatnia_wartosc")
            self.last_write_value = val
        if self.last_write_time is None:
            self.last_write_time = data.get("last_write_time") or data.get("czas_ostatniego_zapisu")

    def export_write_stats(self) -> dict[str, Any]:
        """Serialize persistent EEPROM write stats for HA Store."""
        from datetime import date

        today_str = date.today().isoformat()
        writes_today = self.writes_today if self.today_key == today_str else 0
        return {
            "total_count": self.total_write_count,
            "tracking_since": self.tracking_since or today_str,
            "today_key": today_str,
            "writes_today": writes_today,
            "monthly_writes": dict(self.monthly_writes),
            "writes_by_entity": dict(self.writes_by_entity),
            "last_write_entity": self.last_write_entity,
            "last_write_value": self.last_write_value,
            "last_write_time": self.last_write_time,
        }

    def get_write_stats(self) -> dict[str, Any]:
        """Compute full EEPROM protection statistics (today, MoM, YoY, daily rate)."""
        from datetime import date

        today = date.today()
        today_str = today.isoformat()
        cur_month = today.strftime("%Y-%m")
        prev_year_num, prev_month_num = (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)
        prev_month = f"{prev_year_num:04d}-{prev_month_num:02d}"
        cur_year = f"{today.year:04d}"
        prev_year = f"{today.year - 1:04d}"

        writes_today = self.writes_today if self.today_key == today_str else 0
        writes_this_month = self.monthly_writes.get(cur_month, 0)
        writes_prev_month = self.monthly_writes.get(prev_month)
        writes_this_year = sum(v for k, v in self.monthly_writes.items() if k.startswith(cur_year + "-"))
        prev_year_vals = [v for k, v in self.monthly_writes.items() if k.startswith(prev_year + "-")]
        writes_prev_year = sum(prev_year_vals) if prev_year_vals else None

        since_str = self.tracking_since or today_str
        try:
            since_date = date.fromisoformat(since_str)
            tracked_days = max(1, (today - since_date).days + 1)
        except ValueError:
            since_str = today_str
            tracked_days = 1

        tracked_sum = sum(self.monthly_writes.values())
        if self.total_write_count > tracked_sum and tracked_days <= 30:
            rate_base = tracked_sum
        else:
            rate_base = self.total_write_count
        avg_per_day = round(rate_base / tracked_days, 1)

        return {
            "total_count": self.total_write_count,
            "session_count": self.session_write_count,
            "tracking_since": since_str,
            "tracked_days": tracked_days,
            "today_key": today_str,
            "writes_today": writes_today,
            "writes_this_month": writes_this_month,
            "writes_prev_month": writes_prev_month,
            "writes_this_year": writes_this_year,
            "writes_prev_year": writes_prev_year,
            "avg_per_day": avg_per_day,
            "monthly_writes": dict(self.monthly_writes),
            "last_write_entity": self.last_write_entity,
            "last_write_value": self.last_write_value,
            "last_write_time": self.last_write_time,
            "writes_by_entity": dict(self.writes_by_entity),
            "recent_writes": list(self.writes_log),
        }

    def _record_write(self, entity_id: str, value: Any) -> None:
        """Record an actual write operation to inverter registers."""
        from datetime import datetime
        now = datetime.now()
        now_iso = now.isoformat()
        day_key = now.strftime("%Y-%m-%d")
        month_key = now.strftime("%Y-%m")

        if self.tracking_since is None:
            self.tracking_since = day_key
        if self.today_key != day_key:
            self.today_key = day_key
            self.writes_today = 0

        self.write_count += 1
        self.writes_today += 1
        self.monthly_writes[month_key] = self.monthly_writes.get(month_key, 0) + 1
        if len(self.monthly_writes) > 24:
            keep = sorted(self.monthly_writes.keys())[-24:]
            self.monthly_writes = {k: self.monthly_writes[k] for k in keep}

        self.last_write_entity = entity_id
        self.last_write_value = value
        self.last_write_time = now_iso
        self.writes_by_entity[entity_id] = self.writes_by_entity.get(entity_id, 0) + 1
        self.writes_log.append({
            "timestamp": now_iso,
            "entity_id": entity_id,
            "value": value,
        })
        if len(self.writes_log) > 20:
            self.writes_log.pop(0)

        if callable(self._on_write_callback):
            try:
                self._on_write_callback()
            except Exception:
                pass

    @abstractmethod
    async def async_hold_battery(self) -> None:
        """Put the battery into standby (prevent discharge, allow PV or grid standby)."""
        pass

    @abstractmethod
    async def async_self_consumption(self) -> None:
        """Put the inverter into normal self-consumption mode (automatic discharge to cover home load)."""
        pass

    @abstractmethod
    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge the battery from grid/PV at the specified power limit."""
        pass

    @abstractmethod
    async def async_export_to_grid(self, power_w: int) -> None:
        """Force discharge the battery to grid at the specified power limit (arbitrage)."""
        pass

    @abstractmethod
    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        """Ensure grid export limit register is set properly to prevent throttling."""
        pass

    def is_in_self_consumption(self) -> bool:
        """Return True if the inverter is already confirmed to be in self-consumption mode."""
        return False

    async def async_on_offgrid(self) -> None:
        """Optional safety hook invoked when Off-Grid / blackout is detected before pausing EMS."""
        return None

    async def async_apply_standby_prevention(self) -> None:
        """Optional periodic watchdog hook (no-op on drivers that do not need keepalive)."""
        return None

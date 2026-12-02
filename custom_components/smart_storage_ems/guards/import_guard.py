"""Real-time Zero Import Guard for Smart Storage EMS."""

import logging
import time
from homeassistant.core import HomeAssistant, callback

from ..const import (
    DEFAULT_IMPORT_GUARD_COOLDOWN,
    DEFAULT_IMPORT_GUARD_DURATION,
    DEFAULT_IMPORT_GUARD_THRESHOLD,
)
from ..inverters.base import BaseInverter

_LOGGER = logging.getLogger(__name__)


class ImportGuard:
    """Monitors grid import and switches to self-use after sustained threshold breach."""

    def __init__(
        self,
        hass: HomeAssistant,
        inverter: BaseInverter,
        import_sensor: str | None,
        threshold: float = DEFAULT_IMPORT_GUARD_THRESHOLD,
        duration: int = DEFAULT_IMPORT_GUARD_DURATION,
        cooldown: int = DEFAULT_IMPORT_GUARD_COOLDOWN,
    ) -> None:
        self.hass = hass
        self.inverter = inverter
        self.import_sensor = import_sensor
        self.threshold = max(50.0, float(threshold))
        self.duration = max(0, int(duration))
        self.cooldown = max(0, int(cooldown))
        self._enabled = True
        self._trigger_count = 0
        self._breach_since: float | None = None
        self._last_trigger_ts: float | None = None
        self._pv_surplus_since: float | None = None
        self._active_override: bool = False

    @property
    def enabled(self) -> bool:
        """Return whether guard is enabled."""
        return self._enabled

    @property
    def active_override(self) -> bool:
        """Return True while an ImportGuard self-use override is active."""
        return self._active_override

    @property
    def has_pending_breach(self) -> bool:
        """Return True while waiting for continuous breach duration to elapse."""
        return self._breach_since is not None

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the guard."""
        self._enabled = enabled
        if not enabled:
            self._breach_since = None

    def is_in_cooldown(self, now_ts: float | None = None) -> bool:
        """Return True if guard triggered within the anti-flapping cooldown window."""
        if self._last_trigger_ts is None or self.cooldown <= 0:
            return False
        ts = time.monotonic() if now_ts is None else now_ts
        return (ts - self._last_trigger_ts) < self.cooldown

    def clear_override(self) -> None:
        """Clear active override and PV recovery timer (e.g. on manual mode change)."""
        self._active_override = False
        self._pv_surplus_since = None

    def can_restore_pv_export(
        self,
        pv_w: float,
        load_w: float,
        min_surplus_w: float = 500.0,
        stable_seconds: int = 180,
        now_ts: float | None = None,
    ) -> bool:
        """Return True when cooldown elapsed and PV surplus has been stable long enough to restore C2 Standby."""
        if not self._active_override:
            return False
        ts = time.monotonic() if now_ts is None else now_ts
        if self.is_in_cooldown(ts):
            self._pv_surplus_since = None
            return False

        if (pv_w - load_w) >= min_surplus_w:
            if self._pv_surplus_since is None:
                self._pv_surplus_since = ts
                return False
            if (ts - self._pv_surplus_since) >= stable_seconds:
                self._active_override = False
                self._pv_surplus_since = None
                return True
        else:
            self._pv_surplus_since = None
        return False

    @callback
    def check_and_enforce(
        self,
        current_import_w: float,
        battery_soc_pct: float,
        min_soc_pct: float,
        p_batt_forecast: float = 0.0,
        reserve_hold_active: bool = False,
        is_grid_charging: bool | None = None,
        cheap_valley_hold_active: bool = False,
        pv_export_hold_active: bool = False,
        buy_price_now: float | None = None,
        valley_breakeven_price: float | None = None,
        now_ts: float | None = None,
    ) -> bool:
        """Check if grid import violates zero-import policy and intervene after debounce duration."""
        if not self._enabled:
            self._breach_since = None
            return False

        ts = time.monotonic() if now_ts is None else now_ts

        # If is_grid_charging flag is explicitly provided, respect it;
        # otherwise fallback to p_batt_forecast < -20 for backward compatibility
        grid_charging = (
            is_grid_charging
            if is_grid_charging is not None
            else (p_batt_forecast < -20)
        )

        # Do not intervene if battery is at/below reserve, physical reserve hold is active,
        # intentionally saving battery in cheap tariff valley (C1), or grid charging is active.
        if (
            reserve_hold_active
            or cheap_valley_hold_active
            or battery_soc_pct <= min_soc_pct
            or grid_charging
        ):
            self._breach_since = None
            return False

        # Economic gate when waking battery from high-RCE PV export standby (C2):
        # only discharge battery if grid import now is actually more expensive than
        # replacing that kWh in the upcoming cheap valley (including round-trip + degradation).
        if (
            pv_export_hold_active
            and buy_price_now is not None
            and valley_breakeven_price is not None
            and buy_price_now <= valley_breakeven_price
        ):
            self._breach_since = None
            return False

        # Below threshold: reset debounce timer
        if current_import_w <= self.threshold:
            self._breach_since = None
            return False

        # If inverter is already in self-consumption mode, calling self_consumption() again is a no-op
        # (grid import is due to phase asymmetry or inverter power ceiling, not EMS standby).
        if (
            hasattr(self.inverter, "is_in_self_consumption")
            and self.inverter.is_in_self_consumption() is True
        ):
            self._breach_since = None
            return False

        # Anti-flapping cooldown: do not spam inverter commands while recent override is active
        if self.is_in_cooldown(ts):
            self._breach_since = None
            return False

        # Sustained breach debouncing (filters out brief cloud dips / appliance inrush spikes)
        if self.duration > 0:
            if self._breach_since is None:
                self._breach_since = ts
                return False
            if (ts - self._breach_since) < self.duration:
                return False

        _LOGGER.warning(
            "Strażnik Importu triggered: Grid import %dW > %dW for >=%ds with battery SoC %.1f%%. Enforcing self-consumption.",
            int(current_import_w),
            int(self.threshold),
            self.duration,
            battery_soc_pct,
        )
        self._breach_since = None
        self._last_trigger_ts = ts
        self._active_override = True
        self._pv_surplus_since = None
        self._trigger_count += 1
        self.hass.async_create_task(self.inverter.async_self_consumption())
        return True

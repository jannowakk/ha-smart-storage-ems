"""DataUpdateCoordinator for Smart Storage EMS."""

import asyncio
import collections
from datetime import datetime, timedelta
import logging
import math
from typing import Any

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .power_units import get_power_unit_multiplier, power_state_to_watts
from .const import (
    VERSION,
    LCOS_PLN_PER_KWH,
    ROUND_TRIP_EFFICIENCY,
    ACTION_EXPORT_PV,
    ACTION_FORCE_CHARGE,
    ACTION_FORCE_DISCHARGE,
    ACTION_HOLD_STANDBY,
    ACTION_SELF_CONSUMPTION,
    CONF_BASE_MIN_SOC,
    CONF_EXTERNAL_MIN_SOC_ENTITY,
    CONF_BINARY_SENSOR_OFFGRID,
    CONF_INVERT_BATTERY_POWER,
    DEFAULT_INVERT_BATTERY_POWER,
    CONF_INVERT_OFFGRID_SENSOR,
    DEFAULT_INVERT_OFFGRID_SENSOR,
    CONF_BUY_PRICE_ATTR,
    CONF_BUY_PRICE_ENTITY,
    CONF_BUY_PRICE_STATIC,
    CONF_COST_FUNCTION,
    CONF_EMHASS_TOKEN,
    CONF_EMHASS_URL,
    CONF_ENABLE_EEPROM_COUNTER,
    CONF_OBSERVER_ONLY_MODE,
    DEFAULT_OBSERVER_ONLY_MODE,
    CONF_ALLOW_BATTERY_EXPORT,
    DEFAULT_ALLOW_BATTERY_EXPORT,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_MAX_SOC,
    CONF_MAX_CHARGE_POWER_W,
    CONF_MAX_DISCHARGE_POWER_W,
    CONF_ENABLE_IMPORT_GUARD,
    CONF_ENABLE_PRICE_GUARD,
    DEFAULT_ENABLE_PRICE_GUARD,
    CONF_HOME_OFFICE_MODE,
    DEFAULT_HOME_OFFICE_MODE,
    CONF_G11_PRICE,
    CONF_G12_PRICE_OFFPEAK,
    CONF_G12_PRICE_PEAK,
    CONF_G13_PRICE_T1,
    CONF_G13_PRICE_T2,
    CONF_G13_PRICE_T3,
    CONF_G13S_PRICE_DAY_OFFPEAK,
    CONF_G13S_PRICE_NIGHT,
    CONF_G13S_PRICE_PEAK,
    CONF_HORIZON_STEPS,
    CONF_STEP_MINUTES,
    DEFAULT_STEP_MINUTES,
    CONF_IMPORT_GUARD_DURATION,
    CONF_IMPORT_GUARD_THRESHOLD,
    DEFAULT_IMPORT_GUARD_DURATION,
    DEFAULT_IMPORT_GUARD_THRESHOLD,
    CONF_LOAD_FORECAST_ATTR,
    CONF_LOAD_FORECAST_ENTITY,
    CONF_LOAD_PROFILE_STATIC,
    CONF_MIN_EXPORT_LIMIT,
    CONF_NUMBER_EMS_POWER_LIMIT,
    CONF_NUMBER_EXPORT_LIMIT,
    CONF_OPENMETEO_D3,
    CONF_OPENMETEO_TODAY,
    CONF_OPENMETEO_TOMORROW,
    CONF_OUTSIDE_TEMP_ENTITY,
    CONF_PV_ENERGY_TODAY_ENTITY,
    CONF_PV_ENERGY_TOMORROW_ENTITY,
    CONF_PV_ENERGY_THRESHOLD,
    CONF_PV_FORECAST_ATTR,
    CONF_PV_FORECAST_ENTITY,
    CONF_PV_POWER_THRESHOLD,
    CONF_SCHEDULE_ENTITY,
    CONF_PSE_RCE_MULTIPLIER,
    CONF_SELECT_EMS_MODE,
    CONF_SELECT_INVERTER_MODE,
    CONF_INVERTER_TYPE,
    DEFAULT_INVERTER_TYPE,
    CONF_INVERT_BATTERY_POWER,
    DEFAULT_INVERT_BATTERY_POWER,
    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
    CONF_DEYE_HOLD_MODE,
    CONF_DEYE_MAX_DISCHARGE_CURRENT,
    CONF_DEYE_MAX_GRID_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
    CONF_DEYE_NUMBER_TOU_SOC,
    CONF_DEYE_SELECT_WORK_MODE,
    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
    CONF_DEYE_SWITCH_GRID_CHARGE,
    CONF_DEYE_SWITCH_SELL_SOLAR,
    DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_DEYE_HOLD_MODE,
    DEYE_HOLD_MODE_DISCHARGE_CURRENT,
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
    CONF_HOYMILES_RATED_POWER,
    CONF_HOYMILES_SELECT_EMS_MODE,
    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
    CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT,
    CONF_FOXESS_NUMBER_MIN_SOC,
    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
    CONF_FOXESS_SELECT_WORK_MODE,
    CONF_SOFAR_BUTTON_COMMIT,
    CONF_SOFAR_NUMBER_CHARGE_POWER,
    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
    CONF_SOFAR_SELECT_WORK_MODE,
    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
    CONF_SOLAX_SELECT_MANUAL_MODE,
    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
    CONF_SELL_PRICE_ATTR,
    CONF_SELL_PRICE_ENTITY,
    CONF_SELL_PRICE_MODE,
    CONF_SELL_PRICE_STATIC,
    CONF_SENSOR_BATTERY_POWER,
    CONF_INVERT_GRID_IMPORT,
    DEFAULT_INVERT_GRID_IMPORT,
    CONF_SENSOR_GRID_IMPORT,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    CONF_SOLCAST_D3,
    CONF_SOLCAST_TODAY,
    CONF_SOLCAST_TOMORROW,
    CONF_TARIFF_MODE,
    CONF_WEATHER_ALERT_ENTITY,
    CONF_WINTER_MIN_SOC,
    DEFAULT_BASE_MIN_SOC,
    DEFAULT_COST_FUNCTION,
    DEFAULT_ENABLE_EEPROM_COUNTER,
    DEFAULT_EMHASS_URL,
    DEFAULT_HORIZON_STEPS,
    DEFAULT_PSE_RCE_MULTIPLIER,
    DEFAULT_PV_ENERGY_THRESHOLD,
    DEFAULT_PV_POWER_THRESHOLD,
    DEFAULT_WINTER_MIN_SOC,
    DOMAIN,
    OPERATION_MODE_AUTO,
    OPERATION_MODE_CHARGE,
    OPERATION_MODE_HOLD,
    OPERATION_MODE_SELF_USE,
    SELL_PRICE_MODE_PSE_RCE,
    SELL_PRICE_MODE_SENSOR,
    SELL_PRICE_MODE_STATIC,
    TARIFF_MODE_DYNAMIC,
    TARIFF_MODE_FLAT,
    TARIFF_MODE_G11,
    TARIFF_MODE_G12,
    TARIFF_MODE_G12N,
    TARIFF_MODE_G12R,
    TARIFF_MODE_G12W,
    TARIFF_MODE_G13,
    TARIFF_MODE_G13S,
    TARIFF_MODE_TOU_2ZONE,
    TARIFF_MODE_TOU_WEEKEND,
)
from .contracts import get_critical_configuration_errors, validate_all_entities
from .emhass_client import EmhassClient
from .guards.import_guard import ImportGuard
from .inverters import get_inverter_driver
from .season_manager import SeasonManager, normalize_soc_fraction
from .tariffs.dynamic_parser import parse_dynamic_price_sensor
from .tariffs import (
    PseRceClient,
    generate_g11_chain,
    generate_g12_chain,
    generate_g12n_chain,
    generate_g12r_chain,
    generate_g12w_chain,
    generate_g13_chain,
    generate_g13s_chain,
    is_free_day,
    is_polish_holiday,
)
from .pv_forecast import build_rolling_pv_forecast
from .load_forecast import build_rolling_load_forecast
from .schedule_manager import ScheduleManager, ScheduleArchetypeResult
from .energy_ledger import EnergyLedgerEngine, EnergyLedgerSample

_LOGGER = logging.getLogger(__name__)


class DiagnosticLogHandler(logging.Handler):
    """In-memory circular log handler capturing recent messages for diagnostics."""

    def __init__(self, capacity: int = 15) -> None:
        super().__init__()
        self.buffer: collections.deque[dict[str, Any]] = collections.deque(maxlen=capacity)

    def emit(self, record: logging.LogRecord) -> None:
        if record.levelno >= logging.INFO:
            self.buffer.append(
                {
                    "timestamp": datetime.fromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S"),
                    "level": record.levelname,
                    "logger": record.name.split(".")[-1],
                    "message": record.getMessage(),
                }
            )


class SmartStorageCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Orchestrates EMHASS MPC optimization, inverter HAL, and real-time safety guards."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any], entry_id: str = "default") -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=None,
        )
        self.entry_id = entry_id
        self.config = dict(config)
        self.config.setdefault(CONF_ENABLE_EEPROM_COUNTER, DEFAULT_ENABLE_EEPROM_COUNTER)
        self.observer_only_mode: bool = bool(config.get(CONF_OBSERVER_ONLY_MODE, DEFAULT_OBSERVER_ONLY_MODE))
        session = async_get_clientsession(hass)
        emhass_url = config.get(CONF_EMHASS_URL, DEFAULT_EMHASS_URL)
        emhass_token = config.get(CONF_EMHASS_TOKEN)
        self.emhass = EmhassClient(emhass_url, session, emhass_token)
        self.inverter = get_inverter_driver(hass, config)
        self._sync_inverter_observer_gate()

        raw_ig_thresh = config.get(CONF_IMPORT_GUARD_THRESHOLD)
        raw_ig_dur = config.get(CONF_IMPORT_GUARD_DURATION)
        self.import_guard = ImportGuard(
            hass,
            self.inverter,
            import_sensor=config.get(CONF_SENSOR_GRID_IMPORT),
            threshold=float(raw_ig_thresh) if raw_ig_thresh is not None else DEFAULT_IMPORT_GUARD_THRESHOLD,
            duration=int(float(raw_ig_dur)) if raw_ig_dur is not None else DEFAULT_IMPORT_GUARD_DURATION,
        )
        raw_enable_ig = config.get(CONF_ENABLE_IMPORT_GUARD)
        self.import_guard.self_consumption_runner = self._async_import_guard_self_consumption
        self.import_guard.task_tracker = self.track_task
        self.import_guard.set_enabled(True if raw_enable_ig is None else bool(raw_enable_ig))

        energy_thresh = float(config.get(CONF_PV_ENERGY_THRESHOLD, DEFAULT_PV_ENERGY_THRESHOLD))
        power_thresh = float(config.get(CONF_PV_POWER_THRESHOLD, DEFAULT_PV_POWER_THRESHOLD))
        self.season_manager = SeasonManager(energy_threshold=energy_thresh, power_threshold=power_thresh)
        self.home_office_mode_enabled: bool = bool(config.get(CONF_HOME_OFFICE_MODE, DEFAULT_HOME_OFFICE_MODE))
        self.schedule_manager = ScheduleManager(hass, config)
        self.schedule_manager.home_office_default = self.home_office_mode_enabled
        self.pse_rce = PseRceClient(session)
        self.current_season = "zima"

        self.operation_mode = OPERATION_MODE_AUTO
        self.storm_reserve_enabled = True
        self._last_ems_action = "Inicjalizacja"
        self._target_power = 0.0
        self._config_error: str | None = None
        self._config_error_details: dict[str, Any] | None = None
        self._dynamic_min_soc = config.get(CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC)
        self._reserve_hold_active: bool = False
        self._cheap_valley_hold_active: bool = False
        self._pv_export_hold_active: bool = False
        self._is_grid_charging: bool = False
        self._recommended_action: str = ACTION_SELF_CONSUMPTION
        self._recommended_reason: str = "init"
        self._recommended_power_w: float = 0.0
        self._tariff_mode = config.get(CONF_TARIFF_MODE, TARIFF_MODE_G13)
        self._buy_prices: list[float] = []
        self._buy_prices_start_iso: str = ""
        self._sell_prices: list[float] = []
        self._sell_prices_start_iso: str = ""
        self._pv_forecast: list[float] = []
        self._pv_forecast_source: str = "Inicjalizacja"
        self._load_forecast: list[float] = []
        self._load_forecast_source: str = "Inicjalizacja"
        self._schedule_today: ScheduleArchetypeResult | None = None
        self._schedule_tomorrow: ScheduleArchetypeResult | None = None
        self._active_cost_function: str = "cost"
        self._last_mpc_run: datetime | None = None
        self._last_mpc_success: datetime | None = None
        self._setup_time: datetime = datetime.now()
        self._boot_grace_until: datetime | None = None
        self._last_valid_outside_temp: float | None = None
        self._mpc_in_progress: bool = False
        self._last_mpc_payload: dict[str, Any] | None = None
        self._load_observer_data: dict[str, Any] = {}
        self._load_observer_last_run: datetime | None = None
        self._decision_history: collections.deque[dict[str, Any]] = collections.deque(maxlen=10)
        self._inverter_lock_obj: asyncio.Lock | None = None
        self._mpc_pending_rerun: bool = False
        self._publish_retry_count: int = 0
        self._unloaded: bool = False
        self._background_tasks: set[asyncio.Task[Any]] = set()
        self._is_offgrid_emergency: bool = False
        self._energy_last_tick: datetime | None = None
        self._energy_snapshot: dict[str, Any] = {}
        raw_cap = config.get("battery_capacity") or config.get("battery_capacity_kwh") or 13.8
        try:
            batt_cap_kwh = max(1.0, float(raw_cap))
        except (TypeError, ValueError):
            batt_cap_kwh = 13.8
        self.energy_ledger = EnergyLedgerEngine(
            hass=self.hass,
            entry_id=self.entry_id,
            battery_capacity_kwh=batt_cap_kwh,
            hourly_netting=True,
        )

        pkg_logger = logging.getLogger(__package__ or f"custom_components.{DOMAIN}")
        existing_handlers = [h for h in pkg_logger.handlers if isinstance(h, DiagnosticLogHandler)]
        if existing_handlers:
            self._log_handler = existing_handlers[0]
        else:
            self._log_handler = DiagnosticLogHandler(15)
            pkg_logger.addHandler(self._log_handler)

        self._unsubscribe_listeners: list[Any] = []

    def _record_decision(
        self,
        trigger: str,
        action: str,
        reason: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Record decision in circular RAM buffer for diagnostics (max 10 entries)."""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "timestamp": now_str,
            "trigger": trigger,
            "action": action,
            "reason": reason,
            "details": details or {},
        }
        # Only log if action or trigger changed compared to the latest entry
        if self._decision_history:
            last = self._decision_history[0]
            if last["action"] == action and last["trigger"] == trigger:
                return
        self._decision_history.appendleft(entry)

    @property
    def _inverter_lock(self) -> asyncio.Lock:
        """Lazily create the lock inside the running event loop."""
        if self._inverter_lock_obj is None:
            self._inverter_lock_obj = asyncio.Lock()
        return self._inverter_lock_obj

    def _spawn(self, coro: Any) -> Any:
        """Schedule a background coroutine via hass and track it for cleanup on unload."""
        if self._unloaded:
            if asyncio.iscoroutine(coro):
                coro.close()
            return None
        task = self.hass.async_create_task(coro)
        if isinstance(task, asyncio.Future):
            self.track_task(task)
        return task

    def track_task(self, task: asyncio.Task[Any]) -> asyncio.Task[Any]:
        """Track background task for proper cleanup on unload."""
        if self._unloaded:
            if hasattr(task, "cancel"):
                task.cancel()
            return None  # type: ignore[return-value]
        self._background_tasks.add(task)

        def _on_done(t: asyncio.Task[Any]) -> None:
            self._background_tasks.discard(t)
            if not t.cancelled() and t.exception():
                _LOGGER.error("Background task %s raised unhandled exception: %s", t, t.exception())

        task.add_done_callback(_on_done)
        return task

    async def async_hold_battery(self) -> None:
        """Hold battery unless an off-grid emergency is in progress."""
        if self._is_offgrid_emergency or getattr(self, "observer_only_mode", False):
            return
        await self.inverter.async_hold_battery()

    async def async_charge_battery(self, power_w: int) -> None:
        """Force charge unless an off-grid emergency is in progress."""
        if self._is_offgrid_emergency or getattr(self, "observer_only_mode", False):
            return
        await self.inverter.async_charge_battery(power_w)

    async def async_export_to_grid(self, power_w: int) -> None:
        """Force export unless an off-grid emergency is in progress."""
        if self._is_offgrid_emergency or getattr(self, "observer_only_mode", False):
            return
        await self.inverter.async_export_to_grid(power_w)

    async def async_cancel_tasks(self) -> None:
        """Cancel and wait for all background tasks on integration unload."""
        self._unloaded = True
        if not self._background_tasks:
            return
        tasks = [t for t in self._background_tasks if isinstance(t, asyncio.Future)]
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        self._background_tasks.clear()

    async def async_refresh_schedule(self) -> bool:
        """Evaluate shift work & schedule archetypes for today and tomorrow. Returns True if changed."""
        try:
            today_d = dt_util.now().date()
            tomorrow_d = today_d + timedelta(days=1)
            new_today = await self.schedule_manager.async_evaluate_date(today_d)
            new_tomorrow = await self.schedule_manager.async_evaluate_date(tomorrow_d)

            changed = (
                self._schedule_today is None
                or self._schedule_tomorrow is None
                or self._schedule_today.archetype != new_today.archetype
                or self._schedule_tomorrow.archetype != new_tomorrow.archetype
                or self._schedule_today.source_event_title != new_today.source_event_title
            )
            self._schedule_today = new_today
            self._schedule_tomorrow = new_tomorrow
            if changed:
                self._notify_coordinator_update()
            return changed
        except Exception as err:
            _LOGGER.warning("Coordinator: Error updating schedule archetypes: %s", err)
            return False

    def _sync_inverter_observer_gate(self) -> None:
        """Propagate observer_only_mode to the inverter driver's hardware-level write gate."""
        inv = getattr(self, "inverter", None)
        if inv is not None:
            try:
                inv.observer_only_mode = bool(getattr(self, "observer_only_mode", False))
            except Exception:  # noqa: BLE001
                pass

    def set_observer_only_mode(self, enabled: bool) -> None:
        """Dynamically toggle observer-only mode without full reload."""
        self.observer_only_mode = enabled
        self._sync_inverter_observer_gate()
        if enabled and hasattr(self, "import_guard"):
            # Disarm any pending breach/override so no ImportGuard write can fire in observer mode
            self.import_guard.clear_override()
        self.config[CONF_OBSERVER_ONLY_MODE] = enabled
        if hasattr(self, "energy_ledger"):
            self.energy_ledger.set_mode(enabled)
        _LOGGER.info("Smart Storage EMS: Tryb Obserwatora przełączony na: %s", "WŁĄCZONY" if enabled else "WYŁĄCZONY")
        self._notify_coordinator_update()

    async def async_set_home_office_mode(self, enabled: bool) -> None:
        """Toggle home office workday default and trigger immediate schedule & MPC recalculation."""
        self.home_office_mode_enabled = enabled
        self.config[CONF_HOME_OFFICE_MODE] = enabled
        if hasattr(self, "schedule_manager"):
            self.schedule_manager.home_office_default = enabled
        _LOGGER.info("Smart Storage EMS: Tryb Pracy Zdalnej (Home Office) przełączony na: %s", "WŁĄCZONY" if enabled else "WYŁĄCZONY")
        await self.async_refresh_schedule()
        self._spawn(self.async_run_mpc())
        self._notify_coordinator_update()

    def _in_ha_boot_grace(self, first_error: dict[str, Any] | None = None) -> bool:
        """Return True while HA is booting or within post-boot entity readiness grace window."""
        ha_starting = getattr(self.hass, "is_running", True) is False
        in_grace_window = (
            self._boot_grace_until is not None
            and datetime.now() < self._boot_grace_until
        )
        if not (ha_starting or in_grace_window):
            return False
        if first_error is not None:
            return first_error.get("status") in ("NOT_FOUND", "UNAVAILABLE", "WARNING") and bool(
                first_error.get("entity_id")
            )
        return True

    def check_critical_contracts(self) -> bool:
        """Audit critical/required entities. Engages Safety Halt on critical errors (bypassed in observer mode)."""
        if self.observer_only_mode:
            self._config_error = None
            self._config_error_details = None
            return True

        errors = get_critical_configuration_errors(self.hass, self.config)
        if errors:
            first = errors[0]
            if self._in_ha_boot_grace(first):
                _LOGGER.debug(
                    "HA startup grace: waiting for entity %s (%s) before enforcing EMS control.",
                    first.get("entity_id"),
                    first.get("label"),
                )
                self._last_ems_action = "Oczekiwanie na gotowość encji HA..."
                self._target_power = 0.0
                self._notify_coordinator_update()
                return False

            err_title = f"Błąd konfiguracji: {first['label']}"
            if self._config_error != err_title:
                _LOGGER.error(
                    "KRYTYCZNA BLOKADA BEZPIECZEŃSTWA (Safety Halt): %s (%s) - %s. Wstrzymano sterowanie falownikiem.",
                    first["label"],
                    first["entity_id"],
                    first["issue"],
                )
            self._config_error = err_title
            self._config_error_details = first
            self._last_ems_action = err_title
            self._target_power = 0.0
            self._notify_coordinator_update()
            return False

        if self._config_error is not None:
            _LOGGER.info("Błędy krytyczne konfiguracji zostały rozwiązane. Wznowiono normalną pracę.")
            self._config_error = None
            self._config_error_details = None
            self._last_ems_action = "Autokonsumpcja (Auto)"
            self._notify_coordinator_update()
        return True

    async def async_setup(self) -> None:
        """Set up event listeners for grid import and off-grid monitoring."""
        if getattr(self.hass, "is_running", True) is False:
            self._boot_grace_until = datetime.now() + timedelta(seconds=30)

        await self.energy_ledger.async_load()
        self.energy_ledger.set_mode(self.observer_only_mode)
        self._energy_snapshot = self.energy_ledger.snapshot()
        bus = getattr(self.hass, "bus", None)
        if bus is not None and hasattr(bus, "async_listen_once"):
            self._unsubscribe_listeners.append(
                bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self._async_on_ha_stop)
            )

        import_sensor = self.config.get(CONF_SENSOR_GRID_IMPORT)
        if import_sensor:
            self._unsubscribe_listeners.append(
                async_track_state_change_event(
                    self.hass, [import_sensor], self._async_on_import_change
                )
            )

        schedule_entity = self.config.get(CONF_SCHEDULE_ENTITY)
        if schedule_entity:
            self._unsubscribe_listeners.append(
                async_track_state_change_event(
                    self.hass, [schedule_entity], self._async_on_schedule_entity_change
                )
            )

        # Plan enforcement check every 60 seconds
        self._unsubscribe_listeners.append(
            async_track_time_interval(
                self.hass, self._async_enforce_plan_tick, timedelta(seconds=60)
            )
        )
        self._unsubscribe_listeners.append(
            async_track_time_interval(
                self.hass, self._async_energy_ledger_tick, timedelta(seconds=60)
            )
        )

        # Dedicated clock-aligned MPC run every 30 minutes (:00:15 and :30:15)
        self._unsubscribe_listeners.append(
            async_track_time_change(
                self.hass, self._async_scheduled_mpc_tick, minute=[0, 30], second=15
            )
        )

        # Optional reactive listener for external dynamic Min SoC sensor (Issue #5)
        ext_min_soc_ent = self.config.get(CONF_EXTERNAL_MIN_SOC_ENTITY)
        if ext_min_soc_ent:
            self._unsubscribe_listeners.append(
                async_track_state_change_event(
                    self.hass,
                    [ext_min_soc_ent],
                    self._async_external_min_soc_changed,
                )
            )

        # Reactive listener for Off-Grid / Blackout sensor (instant emergency unlock for EPS/LOAD)
        offgrid_sensor = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        if offgrid_sensor:
            self._unsubscribe_listeners.append(
                async_track_state_change_event(
                    self.hass,
                    [offgrid_sensor],
                    self._async_on_offgrid_change,
                )
            )

        # Check critical configuration contracts
        self.check_critical_contracts()

        # Immediate schedule, tariff, dynamic min SoC & sell prices calculation
        # (Initial async_enforce_plan() runs in __init__.py after RestoreEntity platforms load)
        await self.async_refresh_schedule()
        self.calculate_dynamic_min_soc()
        self.get_buy_prices()
        try:
            await asyncio.wait_for(self.async_get_sell_prices(), timeout=5.0)
        except Exception as err:
            _LOGGER.debug("Initial sell price fetch skipped/timed out before enforce_plan: %s", err)

        # Delayed initial MPC run (gives HA Core and Supervisor 20s to finish booting)
        async def _delayed_initial_mpc(_: Any = None) -> None:
            await asyncio.sleep(20)
            await self.async_run_mpc()

        self._spawn(_delayed_initial_mpc())

    async def _async_external_min_soc_changed(self, event: Any) -> None:
        """Recalculate reserve and trigger MPC when external Min SoC sensor changes."""
        prev_min_soc = self._dynamic_min_soc
        new_min_soc = self.calculate_dynamic_min_soc()
        if abs(new_min_soc - prev_min_soc) >= 0.005:
            _LOGGER.info(
                "External Min SoC changed: %.1f%% -> %.1f%%. Triggering plan enforcement & MPC.",
                prev_min_soc * 100.0,
                new_min_soc * 100.0,
            )
            self._notify_coordinator_update()
            await self.async_enforce_plan()
            self._spawn(self.async_run_mpc())

    async def _async_scheduled_mpc_tick(self, _now: Any) -> None:
        """Scheduled 30-min clock-aligned MPC optimization tick."""
        _LOGGER.info("Executing scheduled clock-aligned MPC optimization cycle")
        await self.async_run_mpc()

    def _simulate_offgrid_pause(self, offgrid_sensor: str | None = None) -> None:
        """Observer mode: record a simulated off-grid pause with ZERO inverter writes."""
        _LOGGER.info("Observer mode: off-grid detected (sensor=%s). Skipping inverter safety hook (simulation only).", offgrid_sensor)
        self._set_recommended_action(ACTION_SELF_CONSUMPTION, "offgrid_halt", 0.0)
        self._last_ems_action = "Tryb Obserwatora (Off-Grid)"
        self._record_decision("Off-Grid", "Pauza (Obserwator)", "Wykryto brak sieci / pracę wyspową. Tryb obserwatora: zapisy do falownika zablokowane (symulacja).")
        self._notify_coordinator_update()

    async def _async_on_offgrid_change(self, event: Any) -> None:
        """Instantly react to grid loss / restoration with highest safety priority."""
        offgrid_sensor = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        if not offgrid_sensor:
            return
        offgrid_state = self.hass.states.get(offgrid_sensor)
        if not offgrid_state or offgrid_state.state in ("unknown", "unavailable"):
            return

        raw_state = str(offgrid_state.state).lower()
        invert_offgrid = bool(self.config.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR))
        is_offgrid = (raw_state in ("off", "false", "0")) if invert_offgrid else (raw_state in ("on", "true", "1"))

        if is_offgrid and self.observer_only_mode:
            self._simulate_offgrid_pause(offgrid_sensor)
        elif is_offgrid:
            _LOGGER.warning("REACTIVE FAILSAFE: Grid loss detected on %s! Instantly releasing inverter to EPS/Off-Grid mode.", offgrid_sensor)
            self._is_offgrid_emergency = True
            async with self._inverter_lock:
                if self.observer_only_mode:
                    # Observer mode was enabled while waiting for the lock: ZERO writes
                    self._is_offgrid_emergency = False
                    self._simulate_offgrid_pause(offgrid_sensor)
                    return
                await self.inverter.async_on_offgrid()
            self._set_recommended_action(ACTION_SELF_CONSUMPTION, "offgrid_halt", 0.0)
            self._last_ems_action = "Zabezpieczenie Off-Grid (Pauza)"
            self._record_decision("Off-Grid", "Pauza", "Natychmiastowe wykrycie braku sieci (odblokowano rozładowanie EPS/LOAD)")
            self._notify_coordinator_update()
        else:
            self._is_offgrid_emergency = False
            if self.observer_only_mode:
                _LOGGER.info("Observer mode: grid restoration detected on %s. Re-evaluating plan (no inverter writes).", offgrid_sensor)
            else:
                _LOGGER.info("REACTIVE FAILSAFE: Grid restoration detected on %s. Rescheduling MPC enforcement.", offgrid_sensor)
            await self.async_enforce_plan()

    def _get_float_state(self, entity_id: str | None, default: float = 0.0) -> float:
        """Safely fetch float state of an entity (supports sensors and weather entities)."""
        if not entity_id:
            return default
        state = self.hass.states.get(entity_id)
        if state is None:
            return default
        try:
            return float(state.state)
        except (ValueError, TypeError):
            # Fallback for weather entities or sensors with temperature attribute
            if "temperature" in state.attributes:
                try:
                    return float(state.attributes["temperature"])
                except (ValueError, TypeError):
                    pass
            return default

    def _get_power_w(self, entity_id: str | None, default: float | None = 0.0) -> float | None:
        """Fetch power sensor value in Watts, automatically scaling kW -> W."""
        if not entity_id:
            return default
        if "_get_float_state" in self.__dict__:
            val = self._get_float_state(entity_id, None)
            if val is None or isinstance(val, bool) or not math.isfinite(val):
                return default
            st = self.hass.states.get(entity_id)
            attrs = getattr(st, "attributes", None) if st is not None else None
            result = val * get_power_unit_multiplier(attrs)
            return result if math.isfinite(result) else default
        return power_state_to_watts(self.hass.states.get(entity_id), default)

    def _get_list_data(
        self,
        entity_id: str | None,
        attr_name: str | None,
        static_str: str | None,
        default_val: float,
        length: int = 96,
    ) -> list[float]:
        """Fetch list data from state attribute or parse comma-separated static string."""
        if entity_id:
            state = self.hass.states.get(entity_id)
            if state:
                if attr_name and attr_name in state.attributes:
                    val = state.attributes[attr_name]
                    if isinstance(val, list):
                        parsed = []
                        for x in val:
                            try:
                                if x is not None:
                                    parsed.append(float(x))
                            except (ValueError, TypeError):
                                pass
                        if parsed:
                            return parsed
                try:
                    if isinstance(state.state, list):
                        parsed_state = []
                        for x in state.state:
                            try:
                                if x is not None:
                                    parsed_state.append(float(x))
                            except (ValueError, TypeError):
                                pass
                        if parsed_state:
                            return parsed_state
                except (ValueError, TypeError):
                    pass

        if static_str:
            try:
                parts = [float(p.strip()) for p in static_str.split(",") if p.strip()]
                if parts:
                    return parts
            except ValueError:
                pass

        return [default_val] * length

    def calculate_dynamic_min_soc(self) -> float:
        """Calculate dynamic seasonal mode and minimum SoC based on thermodynamics, solar & storm alerts."""
        base_min = float(self.config.get(CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC))
        winter_min = float(self.config.get(CONF_WINTER_MIN_SOC, DEFAULT_WINTER_MIN_SOC))

        # 1. Read solar values & outside temperature (clamp slight negative night/microinverter PV draw to 0 W)
        pv_power = max(0.0, self._get_power_w(self.config.get(CONF_SENSOR_PV_POWER), 0.0))
        today_ent = self.config.get(CONF_SOLCAST_TODAY) or self.config.get(CONF_PV_ENERGY_TODAY_ENTITY)
        tomorrow_ent = self.config.get(CONF_SOLCAST_TOMORROW) or self.config.get(CONF_PV_ENERGY_TOMORROW_ENTITY)
        energy_today = self._get_float_state(today_ent, 0.0)
        energy_tomorrow = self._get_float_state(tomorrow_ent, 0.0)

        # Outside temperature (with last-valid cache to survive transient unknown/unavailable readings)
        temp_entity = self.config.get(CONF_OUTSIDE_TEMP_ENTITY)
        raw_temp = self._get_float_state(temp_entity, None) if temp_entity else None
        if raw_temp is not None:
            self._last_valid_outside_temp = raw_temp
            outside_temp = raw_temp
        elif self._last_valid_outside_temp is not None:
            outside_temp = self._last_valid_outside_temp
        else:
            outside_temp = 10.0

        # Storm alert
        alert_entity = self.config.get(CONF_WEATHER_ALERT_ENTITY)
        storm_active = False
        if self.storm_reserve_enabled and alert_entity:
            alert_state = self.hass.states.get(alert_entity)
            if alert_state and alert_state.state in ("on", "true", "1"):
                storm_active = True

        # 2. Determine season (lato / zima)
        self.current_season = self.season_manager.determine_season(
            now_dt=datetime.now(),
            pv_power=pv_power,
            energy_today=energy_today,
            energy_tomorrow=energy_tomorrow,
        )

        # 3. Calculate dynamic Min SoC: prefer external Min SoC sensor if configured & available
        ext_entity = self.config.get(CONF_EXTERNAL_MIN_SOC_ENTITY)
        ext_min_soc: float | None = None
        if ext_entity:
            ext_state = self.hass.states.get(ext_entity)
            if ext_state and ext_state.state not in ("unknown", "unavailable", "", None):
                try:
                    raw_ext = float(ext_state.state)
                    if 0.0 < raw_ext <= 100.0:
                        ext_min_soc = normalize_soc_fraction(raw_ext, -1.0)
                        if ext_min_soc <= 0.0:
                            ext_min_soc = None
                except (ValueError, TypeError):
                    ext_min_soc = None
            if ext_min_soc is None:
                _LOGGER.debug(
                    "External Min SoC entity %s unavailable/invalid – falling back to seasonal reserve.",
                    ext_entity,
                )

        if ext_min_soc is not None:
            min_soc = max(0.05, min(0.95, ext_min_soc))
            # Preserve severe weather / storm reserve uplift on top of external Min SoC (never lower it)
            if storm_active:
                min_soc = max(min_soc, min(0.85, max(min_soc + 0.10, 0.30)))
            min_soc = round(min_soc, 2)
        else:
            min_soc = self.season_manager.calculate_dynamic_min_soc(
                season=self.current_season,
                outside_temp=outside_temp,
                base_min_soc=base_min,
                storm_active=storm_active,
                energy_tomorrow=energy_tomorrow,
                winter_min_soc=winter_min,
            )

        self._dynamic_min_soc = min_soc
        if hasattr(self.inverter, "set_dynamic_min_soc"):
            self.inverter.set_dynamic_min_soc(min_soc)
        return min_soc

    def get_buy_prices(
        self, now_dt: datetime | None = None, horizon: int | None = None
    ) -> list[float]:
        """Compute and cache rolling buy-price chain for the active tariff."""
        if now_dt is None:
            now_dt = dt_util.now()
        else:
            now_dt = dt_util.as_local(now_dt)
        if horizon is None:
            horizon = int(self.config.get(CONF_HORIZON_STEPS, DEFAULT_HORIZON_STEPS))

        tariff_mode = self.config.get(CONF_TARIFF_MODE, TARIFF_MODE_G13)
        self._tariff_mode = tariff_mode

        if tariff_mode == TARIFF_MODE_G13S:
            p_peak = float(self.config.get(CONF_G13S_PRICE_PEAK, 1.25))
            p_day_offpeak = float(self.config.get(CONF_G13S_PRICE_DAY_OFFPEAK, 0.55))
            p_night = float(self.config.get(CONF_G13S_PRICE_NIGHT, 0.60))
            buy_prices = generate_g13s_chain(
                now_dt,
                horizon_steps=horizon,
                p_peak=p_peak,
                p_day_offpeak=p_day_offpeak,
                p_night=p_night,
            )
        elif tariff_mode == TARIFF_MODE_G13:
            t1 = float(self.config.get(CONF_G13_PRICE_T1, 0.90))
            t2 = float(self.config.get(CONF_G13_PRICE_T2, 1.49))
            t3 = float(self.config.get(CONF_G13_PRICE_T3, 0.62))
            buy_prices = generate_g13_chain(now_dt, horizon_steps=horizon, p_t1=t1, p_t2=t2, p_t3=t3)
        elif tariff_mode in (TARIFF_MODE_G12W, TARIFF_MODE_TOU_WEEKEND):
            p_peak = float(self.config.get(CONF_G12_PRICE_PEAK, 1.15))
            p_offpeak = float(self.config.get(CONF_G12_PRICE_OFFPEAK, 0.65))
            buy_prices = generate_g12w_chain(now_dt, horizon_steps=horizon, p_peak=p_peak, p_offpeak=p_offpeak)
        elif tariff_mode in (TARIFF_MODE_G12, TARIFF_MODE_TOU_2ZONE):
            p_peak = float(self.config.get(CONF_G12_PRICE_PEAK, 1.15))
            p_offpeak = float(self.config.get(CONF_G12_PRICE_OFFPEAK, 0.65))
            buy_prices = generate_g12_chain(now_dt, horizon_steps=horizon, p_peak=p_peak, p_offpeak=p_offpeak)
        elif tariff_mode == TARIFF_MODE_G12R:
            p_peak = float(self.config.get(CONF_G12_PRICE_PEAK, 1.15))
            p_offpeak = float(self.config.get(CONF_G12_PRICE_OFFPEAK, 0.65))
            buy_prices = generate_g12r_chain(now_dt, horizon_steps=horizon, p_peak=p_peak, p_offpeak=p_offpeak)
        elif tariff_mode == TARIFF_MODE_G12N:
            p_peak = float(self.config.get(CONF_G12_PRICE_PEAK, 1.15))
            p_offpeak = float(self.config.get(CONF_G12_PRICE_OFFPEAK, 0.65))
            buy_prices = generate_g12n_chain(now_dt, horizon_steps=horizon, p_peak=p_peak, p_offpeak=p_offpeak)
        elif tariff_mode in (TARIFF_MODE_G11, TARIFF_MODE_FLAT):
            p_flat = float(self.config.get(CONF_G11_PRICE, 0.95))
            buy_prices = generate_g11_chain(now_dt, horizon_steps=horizon, p_flat=p_flat)
        else:
            buy_entity = self.config.get(CONF_BUY_PRICE_ENTITY)
            buy_attr = self.config.get(CONF_BUY_PRICE_ATTR, "")
            parsed_buy = (
                parse_dynamic_price_sensor(
                    self.hass.states.get(buy_entity),
                    now_dt=now_dt,
                    horizon=horizon,
                    explicit_attr=buy_attr,
                )
                if buy_entity
                else []
            )
            if parsed_buy:
                buy_prices = parsed_buy
            else:
                buy_prices = self._get_list_data(
                    buy_entity,
                    buy_attr or "list",
                    self.config.get(CONF_BUY_PRICE_STATIC),
                    0.65,
                    horizon,
                )

        # Normalize length to horizon so chart and EMHASS always get exact step count
        normalized = [round(float(p), 4) for p in buy_prices[:horizon]]
        if len(normalized) < horizon:
            fill = normalized[-1] if normalized else 0.65
            normalized.extend([fill] * (horizon - len(normalized)))

        minute_slot = 30 if now_dt.minute >= 30 else 0
        slot_dt = now_dt.replace(minute=minute_slot, second=0, microsecond=0)
        self._buy_prices = normalized
        self._buy_prices_start_iso = slot_dt.isoformat()
        return normalized

    def _is_cheap_buy_price(self, now_dt: datetime) -> bool:
        """Check if current time slot is in a cheap price valley suitable for grid charging."""
        tariff_mode = self.config.get(CONF_TARIFF_MODE, TARIFF_MODE_G13)
        current_price = self._buy_prices[0] if self._buy_prices else None
        d = now_dt.date()
        hour = now_dt.hour

        if tariff_mode == TARIFF_MODE_G13S:
            is_summer = 4 <= now_dt.month <= 9
            if current_price is not None:
                p_day_offpeak = float(self.config.get(CONF_G13S_PRICE_DAY_OFFPEAK, 0.55))
                p_night = float(self.config.get(CONF_G13S_PRICE_NIGHT, 0.60))
                cheap_limit = max(p_day_offpeak, p_night) + 0.03
                return current_price <= cheap_limit
            # Time fallback:
            if hour < 7 or hour >= 21:
                return True
            if is_summer and 9 <= hour < 17:
                return True
            if not is_summer and 10 <= hour < 15:
                return True
            return False

        if tariff_mode == TARIFF_MODE_G13:
            t3 = float(self.config.get(CONF_G13_PRICE_T3, 0.62))
            if current_price is not None:
                return current_price <= (t3 + 0.03)
            # Fallback to direct time check
            if is_free_day(d):
                return True
            is_winter = now_dt.month in (10, 11, 12, 1, 2, 3)
            if 7 <= hour < 13:
                return False  # T1 peak
            if (is_winter and 16 <= hour < 21) or (not is_winter and 19 <= hour < 22):
                return False  # T2 peak
            return True  # T3 valley

        if tariff_mode in (TARIFF_MODE_G12W, TARIFF_MODE_TOU_WEEKEND):
            if is_free_day(d):
                return True
            return (13 <= hour < 15) or (hour >= 22 or hour < 6)

        if tariff_mode in (TARIFF_MODE_G12, TARIFF_MODE_TOU_2ZONE):
            return (13 <= hour < 15) or (hour >= 22 or hour < 6)

        if tariff_mode == TARIFF_MODE_G12R:
            return (13 <= hour < 16) or (hour >= 22 or hour < 7)

        if tariff_mode == TARIFF_MODE_G12N:
            if d.weekday() == 6 or is_polish_holiday(d):
                return True
            return (13 <= hour < 15) or (hour >= 22 or hour < 6)

        if tariff_mode in (TARIFF_MODE_G11, TARIFF_MODE_FLAT):
            return False

        # Custom / dynamic buy price sensor:
        if current_price is not None and len(self._buy_prices) > 1:
            sorted_prices = sorted(self._buy_prices)
            cutoff_idx = int(len(sorted_prices) * 0.35)
            cheap_threshold = sorted_prices[cutoff_idx]
            return current_price <= cheap_threshold

        return True

    async def async_get_sell_prices(
        self, now_dt: datetime | None = None, horizon: int | None = None
    ) -> list[float]:
        """Compute rolling sell-price chain (PSE RCE, sensor, or static)."""
        if now_dt is None:
            now_dt = dt_util.now()
        else:
            now_dt = dt_util.as_local(now_dt)
        if horizon is None:
            horizon = int(self.config.get(CONF_HORIZON_STEPS, DEFAULT_HORIZON_STEPS))

        sell_mode = self.config.get(CONF_SELL_PRICE_MODE, SELL_PRICE_MODE_PSE_RCE)

        if sell_mode == SELL_PRICE_MODE_PSE_RCE:
            multiplier = float(
                self.config.get(CONF_PSE_RCE_MULTIPLIER, DEFAULT_PSE_RCE_MULTIPLIER)
            )
            sell_prices = await self.pse_rce.async_get_rolling_rce_chain(
                now_dt=now_dt,
                horizon_steps=horizon,
                multiplier=multiplier,
                default_price=0.40,
                allow_negative=True,
            )
        elif sell_mode == SELL_PRICE_MODE_SENSOR:
            sell_entity = self.config.get(CONF_SELL_PRICE_ENTITY)
            sell_attr = self.config.get(CONF_SELL_PRICE_ATTR, "")
            parsed_sell = (
                parse_dynamic_price_sensor(
                    self.hass.states.get(sell_entity),
                    now_dt=now_dt,
                    horizon=horizon,
                    explicit_attr=sell_attr,
                )
                if sell_entity
                else []
            )
            if parsed_sell:
                sell_prices = parsed_sell
            else:
                sell_prices = self._get_list_data(
                    sell_entity,
                    sell_attr or "list",
                    self.config.get(CONF_SELL_PRICE_STATIC),
                    0.40,
                    horizon,
                )
        else:  # static
            raw_static = self.config.get(CONF_SELL_PRICE_STATIC)
            static_val = float(raw_static) if raw_static not in (None, "") else 0.40
            sell_prices = [static_val] * horizon

        normalized = [round(float(p), 4) for p in sell_prices[:horizon]]
        if len(normalized) < horizon:
            fill = normalized[-1] if normalized else 0.40
            normalized.extend([fill] * (horizon - len(normalized)))

        minute_slot = 30 if now_dt.minute >= 30 else 0
        slot_dt = now_dt.replace(minute=minute_slot, second=0, microsecond=0)
        self._sell_prices = normalized
        self._sell_prices_start_iso = slot_dt.isoformat()
        return normalized

    async def async_run_mpc(self) -> bool:
        """Execute full MPC optimization cycle with transient error retry."""
        if not self.check_critical_contracts():
            if self._in_ha_boot_grace():
                _LOGGER.debug("Pominięto cykl MPC podczas rozruchu HA: oczekiwanie na gotowość encji.")
            else:
                _LOGGER.warning("Pominięto cykl MPC: aktywna blokada bezpieczeństwa (błąd konfiguracji).")
            return False

        if self._mpc_in_progress:
            _LOGGER.debug("MPC run already in progress; queuing pending re-run.")
            self._mpc_pending_rerun = True
            return False

        self._mpc_in_progress = True
        try:
            self._last_mpc_run = datetime.now()

            horizon = int(self.config.get(CONF_HORIZON_STEPS, DEFAULT_HORIZON_STEPS))
            configured_cost_func = self.config.get(CONF_COST_FUNCTION, DEFAULT_COST_FUNCTION)

            pv_forecast, pv_source = build_rolling_pv_forecast(
                hass=self.hass,
                solcast_today=self.config.get(CONF_SOLCAST_TODAY),
                solcast_tomorrow=self.config.get(CONF_SOLCAST_TOMORROW),
                solcast_d3=self.config.get(CONF_SOLCAST_D3),
                openmeteo_today=self.config.get(CONF_OPENMETEO_TODAY),
                openmeteo_tomorrow=self.config.get(CONF_OPENMETEO_TOMORROW),
                openmeteo_d3=self.config.get(CONF_OPENMETEO_D3),
                custom_entity=self.config.get(CONF_PV_FORECAST_ENTITY),
                custom_attr=self.config.get(CONF_PV_FORECAST_ATTR, "list"),
                horizon_steps=horizon,
            )
            self._pv_forecast = pv_forecast
            self._pv_forecast_source = pv_source
            await self.async_refresh_schedule()
            arch_today = self._schedule_today.archetype if self._schedule_today else None
            arch_tomorrow = self._schedule_tomorrow.archetype if self._schedule_tomorrow else None

            load_now = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 400.0)
            load_forecast, load_source = build_rolling_load_forecast(
                hass=self.hass,
                now_dt=dt_util.now(),
                custom_entity=self.config.get(CONF_LOAD_FORECAST_ENTITY),
                custom_attr=self.config.get(CONF_LOAD_FORECAST_ATTR, "list"),
                custom_static=self.config.get(CONF_LOAD_PROFILE_STATIC),
                current_load_w=load_now,
                horizon_steps=horizon,
                default_base_power=400.0,
                archetype_today=arch_today,
                archetype_tomorrow=arch_tomorrow,
            )
            self._load_forecast = load_forecast
            self._load_forecast_source = load_source
            buy_prices = self.get_buy_prices(datetime.now(), horizon)
            sell_prices = await self.async_get_sell_prices(datetime.now(), horizon)

            # Dynamic Cost Function calculation (replicated from EMHASS active costfun logic)
            if configured_cost_func == "auto":
                near_horizon = min(4, len(sell_prices))
                price_data = [float(p) for p in sell_prices[:near_horizon] if p is not None]
                buy_data = [float(b) for b in buy_prices[:near_horizon] if b is not None]

                avg_sell = (sum(price_data) / len(price_data)) if price_data else 0.0
                max_sell = max(price_data) if price_data else 0.0
                max_idx = price_data.index(max_sell) if price_data and max_sell in price_data else 0
                buy_at_max = buy_data[max_idx] if max_idx < len(buy_data) else 0.62

                is_price_spike = (max_sell > avg_sell * 1.6) and (max_sell > 1.2 * buy_at_max)

                if is_price_spike:
                    cost_func = "profit"
                elif self.current_season == "lato":
                    cost_func = "self-consumption"
                else:
                    cost_func = "cost"
            else:
                cost_func = configured_cost_func

            self._active_cost_function = cost_func

            soc = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 50.0) / 100.0
            pv_now = max(0.0, self._get_power_w(self.config.get(CONF_SENSOR_PV_POWER), 0.0))
            load_now = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 400.0)
            min_soc = self.calculate_dynamic_min_soc()
            is_winter = (self.current_season == "zima")
            # W zimie dążymy do bezpiecznego min_soc (ochrona zasilania),
            # w lecie soc_final wiążemy ze stabilnym buforem (np. soc_init ograniczonym do rozsądnego zakresu)
            final_soc = min_soc if is_winter else max(min_soc, min(0.80, soc))
            deficit_cost = 1.0 if is_winter else 0.40

            emhass_limits = self._resolve_emhass_battery_limits()

            payload = EmhassClient.build_mpc_payload(
                pv_forecast=pv_forecast,
                load_forecast=load_forecast,
                buy_prices=buy_prices,
                sell_prices=sell_prices,
                soc_init=soc,
                soc_final=final_soc,
                min_soc=min_soc,
                pv_now=pv_now,
                load_now=load_now,
                horizon=horizon,
                cost_function=cost_func,
                soc_deficit_cost=deficit_cost,
                battery_charge_power_max=emhass_limits["battery_charge_power_max"],
                battery_discharge_power_max=emhass_limits["battery_discharge_power_max"],
                battery_nominal_energy_capacity_kwh=emhass_limits["battery_capacity_kwh"],
                battery_max_soc=emhass_limits["battery_max_soc"],
                allow_battery_export=emhass_limits["allow_battery_export"],
                optimization_time_step=emhass_limits["optimization_time_step"],
            )

            _LOGGER.info("Starting EMHASS MPC optimization cycle (horizon: %d steps)", horizon)
            self._last_mpc_payload = payload
            success = await self.emhass.async_run_mpc_optimization(payload)
            if not success:
                # Retry once after 10s (handles transient 502 Bad Gateway during HA restart)
                _LOGGER.warning("EMHASS MPC optimization failed (possible transient 502). Retrying in 10s...")
                await asyncio.sleep(10)
                success = await self.emhass.async_run_mpc_optimization(payload)

            if success:
                published = await self.emhass.async_publish_data()
                if not published:
                    _LOGGER.warning("EMHASS MPC optimization succeeded, but data publishing failed; will retry on next cycle.")
                    self._last_ems_action = "Błąd publikacji danych EMHASS"
                    self._last_mpc_success = None
                    if self._publish_retry_count < 2:
                        self._publish_retry_count += 1
                        if not self._unloaded:
                            self._mpc_pending_rerun = True
                    else:
                        self._publish_retry_count = 0
                        _LOGGER.warning("EMHASS publish-data failed repeatedly. Aborting immediate retry to prevent infinite loop.")
                    self._notify_coordinator_update()
                    return False
                self._publish_retry_count = 0
                await self.async_enforce_plan()
                self._last_mpc_success = datetime.now()
            else:
                self._last_ems_action = "Błąd połączenia / optymalizacji EMHASS"
                self._notify_coordinator_update()
            return success
        finally:
            self._mpc_in_progress = False
            if self._mpc_pending_rerun and not self._unloaded:
                self._mpc_pending_rerun = False
                _LOGGER.info("Executing queued MPC optimization cycle triggered during previous run.")
                self._spawn(self.async_run_mpc())

    @property
    def inverter_write_count(self) -> int:
        """Return total physical inverter register/EEPROM write count (lifetime cumulative)."""
        if hasattr(self, "inverter") and self.inverter:
            return getattr(self.inverter, "total_write_count", getattr(self.inverter, "write_count", 0))
        return 0

    async def async_refresh_load_observer(self) -> None:
        """Run passive P85 load observer calculation in background."""
        load_ent = self.config.get(CONF_SENSOR_LOAD_POWER)
        if not load_ent:
            return
        try:
            from .load_observer import async_compute_p85_load_profile
            res = await async_compute_p85_load_profile(self.hass, load_ent)
            if res:
                self._load_observer_data = res
                self._load_observer_last_run = dt_util.now()
                self._notify_coordinator_update()
                _LOGGER.info("Coordinator: Passive P85 load profile observer updated successfully")
        except Exception as err:
            _LOGGER.debug("Coordinator: Load observer background refresh skipped (%s)", err)


    async def _async_update_data(self) -> dict[str, Any]:
        """Coordinator initial data load / manual refresh."""
        if self._last_mpc_success is not None:
            await self.async_run_mpc()
        return {
            "operation_mode": self.operation_mode,
            "last_action": self._last_ems_action,
            "target_power": self._target_power,
            "dynamic_min_soc": self._dynamic_min_soc,
            "season": self.current_season,
            "import_guard_enabled": self.import_guard.enabled,
            "reserve_hold_active": self._reserve_hold_active,
            "last_mpc_run": self._last_mpc_success.isoformat() if self._last_mpc_success else None,
            "pv_forecast": self._pv_forecast,
            "pv_forecast_source": self._pv_forecast_source,
            "load_forecast": self._load_forecast,
            "load_forecast_source": self._load_forecast_source,
            "schedule_archetype_today": self._schedule_today.archetype if self._schedule_today else None,
            "schedule_archetype_tomorrow": self._schedule_tomorrow.archetype if self._schedule_tomorrow else None,
            "schedule_home_occupied": self._schedule_today.is_home_occupied if self._schedule_today else False,
            "active_cost_function": self._active_cost_function,
            "inverter_write_count": self.inverter_write_count,
        }

    async def _async_enforce_plan_tick(self, _now: Any) -> None:
        """Periodic watchdog tick (runs every 60s). Only enforces plan on state transitions."""
        now_dt = datetime.now()
        # Trigger background passive P85 load observer once daily (approx every 23h), independent of mode/watchdog
        now_dt_tz = dt_util.now()
        if self._load_observer_last_run is None or (now_dt_tz - self._load_observer_last_run).total_seconds() > 82800:
            self._spawn(self.async_refresh_load_observer())

        # Watchdog: ensure MPC has run successfully
        if not self._mpc_in_progress:
            if self._last_mpc_success is None:
                # If 45s passed since setup and no successful run yet, trigger retry
                if (now_dt - self._setup_time) >= timedelta(seconds=45):
                    _LOGGER.info("Initial MPC run pending or failed on boot. Triggering watchdog run...")
                    self._spawn(self.async_run_mpc())
            elif (now_dt - self._last_mpc_success) > timedelta(minutes=35):
                _LOGGER.warning(
                    "MPC watchdog triggered! No successful run for %s. Forcing async_run_mpc()",
                    now_dt - self._last_mpc_success,
                )
                self._spawn(self.async_run_mpc())

        # Periodic schedule poll (every 60s) to catch external CalDAV/Google Calendar changes
        schedule_ent = self.config.get(CONF_SCHEDULE_ENTITY)
        if schedule_ent and schedule_ent.startswith("calendar."):
            changed = await self.async_refresh_schedule()
            if changed:
                _LOGGER.info(
                    "Coordinator: Calendar poll detected change (Today: %s, Tomorrow: %s). Triggering MPC update.",
                    self._schedule_today.archetype if self._schedule_today else "None",
                    self._schedule_tomorrow.archetype if self._schedule_tomorrow else "None",
                )
                self._spawn(self.async_run_mpc())

        # Check if battery reserve protection state transitioned between 30m MPC cycles
        soc = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 50.0) / 100.0
        reserve_triggered = soc <= self._dynamic_min_soc
        reserve_released = self._reserve_hold_active and (soc >= (self._dynamic_min_soc + 0.02))

        if (reserve_triggered and not self._reserve_hold_active) or reserve_released:
            _LOGGER.debug(
                "Reserve hold transition detected during watchdog tick (soc=%.1f%%). Enforcing plan.",
                soc * 100,
            )
            await self.async_enforce_plan()
            return

        # Re-evaluate pending ImportGuard breach in case import sensor stayed constant without state events
        if self.import_guard.has_pending_breach and self._config_error is None and not self.observer_only_mode:
            import_ent = self.config.get(CONF_SENSOR_GRID_IMPORT)
            if import_ent:
                import_w = self._apply_grid_import_sign(self._get_power_w(import_ent, 0.0))
                self._evaluate_import_guard(import_w)

        # Controlled restore to PV Export Standby (C2) after ImportGuard cooldown + stable PV surplus
        if self.import_guard.active_override and self.operation_mode == OPERATION_MODE_AUTO:
            pv_now_w = max(0.0, self._get_power_w(self.config.get(CONF_SENSOR_PV_POWER), 0.0))
            load_now_w = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 0.0)
            if self.import_guard.can_restore_pv_export(pv_now_w, load_now_w):
                _LOGGER.info(
                    "Strażnik Importu: nadwyżka PV ustabilizowana (PV %.0fW, Dom %.0fW). Przywracam realizację planu MPC.",
                    pv_now_w,
                    load_now_w,
                )
                await self.async_enforce_plan()

        # Passive mode watchdog keepalive (no-op on drivers that do not need it; keeps Sofar G3 Passive Mode alive)
        inverter = getattr(self, "inverter", None)
        inverter_lock = getattr(self, "_inverter_lock", None)
        standby_fn = getattr(inverter, "async_apply_standby_prevention", None)
        if (
            callable(standby_fn)
            and inverter_lock is not None
            and self._config_error is None
            and not getattr(self, "observer_only_mode", False)
            and not getattr(self, "_is_offgrid_emergency", False)
        ):
            async with inverter_lock:
                res = standby_fn()
                if asyncio.iscoroutine(res):
                    await res

    def _set_recommended_action(self, action: str, reason: str, power_w: float = 0.0) -> None:
        """Update machine-readable recommended action state for custom YAML automations."""
        self._recommended_action = action
        self._recommended_reason = reason
        self._recommended_power_w = float(power_w)

    def _resolve_emhass_battery_limits(self) -> dict[str, Any]:
        """Resolve battery & inverter limits from config to keep EMHASS synchronized with SSE."""
        def _pos_float(val: Any) -> float | None:
            if val in (None, ""):
                return None
            try:
                f = float(val)
                return f if f > 0 else None
            except (ValueError, TypeError):
                return None

        inv_type = str(self.config.get(CONF_INVERTER_TYPE, DEFAULT_INVERTER_TYPE)).lower()
        charge_w = _pos_float(self.config.get(CONF_MAX_CHARGE_POWER_W))
        discharge_w = _pos_float(self.config.get(CONF_MAX_DISCHARGE_POWER_W))

        if inv_type == "deye":
            volt_ent = self.config.get(CONF_DEYE_SENSOR_BATTERY_VOLTAGE)
            nom_v = _pos_float(self.config.get(CONF_DEYE_BATTERY_NOMINAL_VOLTAGE)) or DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE
            volt = self._get_float_state(volt_ent, nom_v) if volt_ent else nom_v
            if volt <= 0:
                volt = nom_v
            if charge_w is None:
                cap_chg_a = _pos_float(self.config.get(CONF_DEYE_MAX_GRID_CHARGE_CURRENT))
                if cap_chg_a is not None:
                    charge_w = round(cap_chg_a * volt, 0)
            if discharge_w is None:
                cap_dis_a = _pos_float(self.config.get(CONF_DEYE_MAX_DISCHARGE_CURRENT))
                if cap_dis_a is not None:
                    discharge_w = round(cap_dis_a * volt, 0)
        elif inv_type == "hoymiles":
            rated_w = _pos_float(self.config.get(CONF_HOYMILES_RATED_POWER))
            if rated_w is not None:
                if charge_w is None:
                    charge_w = rated_w
                if discharge_w is None:
                    discharge_w = rated_w

        cap_kwh = _pos_float(self.config.get(CONF_BATTERY_CAPACITY_KWH))
        max_soc = _pos_float(self.config.get(CONF_BATTERY_MAX_SOC))
        allow_export = bool(self.config.get(CONF_ALLOW_BATTERY_EXPORT, DEFAULT_ALLOW_BATTERY_EXPORT))
        try:
            step_min = int(self.config.get(CONF_STEP_MINUTES, DEFAULT_STEP_MINUTES))
        except (ValueError, TypeError):
            step_min = DEFAULT_STEP_MINUTES

        return {
            "battery_charge_power_max": charge_w,
            "battery_discharge_power_max": discharge_w,
            "battery_capacity_kwh": cap_kwh,
            "battery_max_soc": max_soc,
            "allow_battery_export": allow_export,
            "optimization_time_step": step_min if step_min > 0 else DEFAULT_STEP_MINUTES,
        }

    async def async_enforce_plan(self) -> None:
        """Translate MPC forecast sensors into concrete inverter actions (blocked in observer mode)."""
        async with self._inverter_lock:
            await self._async_enforce_plan_internal()

    async def _async_enforce_plan_internal(self) -> None:
        """Internal serialized implementation of async_enforce_plan."""
        # 1. Off-Grid Safety Check (highest priority: must run before contracts or observer mode)
        offgrid_sensor = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        if offgrid_sensor:
            offgrid_state = self.hass.states.get(offgrid_sensor)
            if offgrid_state and offgrid_state.state not in ("unknown", "unavailable"):
                raw_state = str(offgrid_state.state).lower()
                invert_offgrid = bool(self.config.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR))
                is_offgrid = (raw_state in ("off", "false", "0")) if invert_offgrid else (raw_state in ("on", "true", "1"))
                if is_offgrid:
                    if self.observer_only_mode:
                        # Observer mode: ZERO inverter writes, simulate only
                        self._simulate_offgrid_pause(offgrid_sensor)
                        return
                    _LOGGER.info("Off-Grid detected! Running inverter safety hook and suspending EMS writes (sensor=%s, invert=%s).", offgrid_sensor, invert_offgrid)
                    # Lock is already held by async_enforce_plan (asyncio.Lock is not re-entrant)
                    await self.inverter.async_on_offgrid()
                    self._set_recommended_action(ACTION_SELF_CONSUMPTION, "offgrid_halt", 0.0)
                    self._last_ems_action = "Zabezpieczenie Off-Grid (Pauza)"
                    self._record_decision("Off-Grid", "Pauza", "Wykryto pracę wyspową / off-grid (odblokowano rozładowanie awaryjne)")
                    self._notify_coordinator_update()
                    return

        if self.observer_only_mode:
            p_batt = self._get_float_state("sensor.p_batt_forecast", 0.0)
            p_grid = self._get_float_state("sensor.p_grid_forecast", 0.0)
            soc = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 50.0) / 100.0
            self._target_power = p_batt
            now_dt = dt_util.now()
            is_cheap_zone = self._is_cheap_buy_price(now_dt)
            enable_price_guard = self.config.get(CONF_ENABLE_PRICE_GUARD, DEFAULT_ENABLE_PRICE_GUARD)
            allow_battery_export = bool(self.config.get(CONF_ALLOW_BATTERY_EXPORT, DEFAULT_ALLOW_BATTERY_EXPORT))
            is_cheap = is_cheap_zone if enable_price_guard else True
            if soc <= self._dynamic_min_soc:
                if p_batt < -20 and p_grid > 50 and is_cheap:
                    self._set_recommended_action(ACTION_FORCE_CHARGE, "reserve_grid_charge", abs(p_batt))
                else:
                    self._set_recommended_action(ACTION_HOLD_STANDBY, "reserve_protection", 0.0)
            elif p_batt < -20 and p_grid > 50 and is_cheap:
                self._set_recommended_action(ACTION_FORCE_CHARGE, "mpc_force_charge", abs(p_batt))
            elif p_grid < -50 and p_batt > 50:
                if allow_battery_export:
                    load_now = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 0.0)
                    self._set_recommended_action(ACTION_FORCE_DISCHARGE, "mpc_force_discharge", abs(p_grid) + load_now)
                else:
                    self._set_recommended_action(ACTION_SELF_CONSUMPTION, "battery_export_blocked", 0.0)
            elif is_cheap_zone and (-20 <= p_batt <= 20):
                self._set_recommended_action(ACTION_HOLD_STANDBY, "cheap_valley_hold", 0.0)
            elif (-20 <= p_batt <= 20) and p_grid < -50 and allow_battery_export and (self._sell_prices[0] if self._sell_prices else 0.40) > (self._buy_prices[0] if self._buy_prices else 0.90):
                self._set_recommended_action(ACTION_EXPORT_PV, "pv_export_high_rce", 0.0)
            else:
                self._set_recommended_action(ACTION_SELF_CONSUMPTION, "mpc_self_consumption", 0.0)

            self._last_ems_action = "Tryb Obserwatora (Tylko Symulacja)"
            self._record_decision(
                "Obserwator",
                "Symulacja",
                f"Obserwacja planu: Moc zadana {p_batt:.0f} W (zalecana akcja: {self._recommended_action}). Zapisy do falownika zablokowane.",
                {"target_power_w": p_batt, "recommended_action": self._recommended_action},
            )
            self._notify_coordinator_update()
            return

        if not self.check_critical_contracts():
            _LOGGER.debug("Pominięto sterowanie falownikiem: aktywna blokada bezpieczeństwa z powodu błędu konfiguracji.")
            return

        self.get_buy_prices()

        # 2. Export Limit Check (only when explicitly configured with a positive limit)
        min_export_limit = self.config.get(CONF_MIN_EXPORT_LIMIT)
        if min_export_limit is not None:
            try:
                min_limit_val = int(float(min_export_limit))
                if min_limit_val > 0:
                    await self.inverter.async_ensure_export_limit(min_limit_val)
            except (ValueError, TypeError):
                pass

        # 3. Manual Overrides
        if self.operation_mode != OPERATION_MODE_AUTO:
            self._reserve_hold_active = False
            self._cheap_valley_hold_active = False
            self._pv_export_hold_active = False
            self.import_guard.clear_override()

        if self.operation_mode == OPERATION_MODE_HOLD:
            self._is_grid_charging = False
            self._set_recommended_action(ACTION_HOLD_STANDBY, "manual_standby", 0.0)
            await self.async_hold_battery()
            self._last_ems_action = "Ręczny Standby (Hold)"
            self._record_decision("Tryb Ręczny", "Standby (Hold)", "Użytkownik wybrał tryb hold_standby")
            self._notify_coordinator_update()
            return
        if self.operation_mode == OPERATION_MODE_CHARGE:
            self._is_grid_charging = True
            self._set_recommended_action(ACTION_FORCE_CHARGE, "manual_force_charge", 3000.0)
            await self.async_charge_battery(3000)
            self._last_ems_action = "Ręczne Wymuszone Ładowanie"
            self._record_decision("Tryb Ręczny", "Wymuszone Ładowanie (3000W)", "Użytkownik wybrał tryb force_charge")
            self._notify_coordinator_update()
            return
        if self.operation_mode == OPERATION_MODE_SELF_USE:
            self._is_grid_charging = False
            self._set_recommended_action(ACTION_SELF_CONSUMPTION, "manual_self_use", 0.0)
            await self.inverter.async_self_consumption()
            self._last_ems_action = "Czysta Autokonsumpcja"
            self._record_decision("Tryb Ręczny", "Czysta Autokonsumpcja", "Użytkownik wybrał tryb self_use (Bypass EMS)")
            self._notify_coordinator_update()
            return

        # 4. Automatic MPC Mode
        p_batt = self._get_float_state("sensor.p_batt_forecast", 0.0)
        p_grid = self._get_float_state("sensor.p_grid_forecast", 0.0)
        soc = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 50.0) / 100.0
        self._target_power = p_batt
        now_dt = dt_util.now()
        enable_price_guard = self.config.get(CONF_ENABLE_PRICE_GUARD, DEFAULT_ENABLE_PRICE_GUARD)
        allow_battery_export = bool(self.config.get(CONF_ALLOW_BATTERY_EXPORT, DEFAULT_ALLOW_BATTERY_EXPORT))
        is_cheap_zone = self._is_cheap_buy_price(now_dt)
        is_cheap = is_cheap_zone if enable_price_guard else True

        # Check Reserve Protection state (hysteresis: enter at <= min_soc, exit at min_soc + 2%)
        is_reserve = soc <= self._dynamic_min_soc or (self._reserve_hold_active and soc < (self._dynamic_min_soc + 0.02))

        # Scenario 1: Battery is in Reserve Protection (SoC <= min_soc)
        if is_reserve:
            self._cheap_valley_hold_active = False
            self._pv_export_hold_active = False
            self.import_guard.clear_override()
            # If EMHASS planned grid charging in an allowed/cheap price zone, charge from grid
            if p_batt < -20 and p_grid > 50 and is_cheap:
                charge_power = int(round(abs(p_batt) / 100.0) * 100)
                self._is_grid_charging = True
                self._reserve_hold_active = True
                self._set_recommended_action(ACTION_FORCE_CHARGE, "reserve_grid_charge", charge_power)
                await self.async_charge_battery(charge_power)
                self._last_ems_action = f"Ładowanie z sieci ({charge_power}W)"
                decision_reason = "Plan EMHASS w taniej dolinie cenowej (doładowanie rezerwy)" if enable_price_guard else "Plan EMHASS (pełna autonomia solvera, doładowanie rezerwy)"
                self._record_decision(
                    "EMHASS MPC",
                    f"Ładowanie z sieci ({charge_power}W)",
                    decision_reason,
                    {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1), "min_soc": round(self._dynamic_min_soc * 100, 1)},
                )
            else:
                # In all other cases while in reserve: STRICT STANDBY HOLD (never self_consumption or export!)
                self._is_grid_charging = False
                self._reserve_hold_active = True
                self._set_recommended_action(
                    ACTION_HOLD_STANDBY,
                    "price_guard_blocked_reserve" if (p_batt < -20 and p_grid > 50 and not is_cheap) else "reserve_protection",
                    0.0,
                )
                await self.async_hold_battery()

                if p_batt < -20 and p_grid > 50 and not is_cheap:
                    charge_power = int(round(abs(p_batt) / 100.0) * 100)
                    _LOGGER.warning(
                        "EMS: EMHASS requested grid charge (%dW, p_grid=%.0fW), but blocked by price guard in peak zone! Battery at reserve (%.1f%% <= %.1f%%) -> Standby",
                        charge_power,
                        p_grid,
                        soc * 100,
                        self._dynamic_min_soc * 100,
                    )
                    self._last_ems_action = f"Blokada Szczytu Cenowego (Standby {charge_power}W)"
                    self._record_decision(
                        "Safety Price Guard",
                        f"Blokada Szczytu Cenowego (Standby {charge_power}W)",
                        f"EMHASS żądał importu w drogiej strefie taryfowej. Zablokowano ładowanie z sieci. SoC ({soc*100:.1f}%) <= Min SoC ({self._dynamic_min_soc*100:.1f}%): utrzymano Standby.",
                        {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1)},
                    )
                else:
                    self._last_ems_action = "Ochrona Rezerwy (Standby)"
                    self._record_decision(
                        "Ochrona Rezerwy",
                        "Standby (Zamrożenie)",
                        f"SoC ({soc*100:.1f}%) <= Min SoC ({self._dynamic_min_soc*100:.1f}%). Zabezpieczenie rezerwy.",
                        {"soc": round(soc * 100, 1), "min_soc": round(self._dynamic_min_soc * 100, 1)},
                    )

        # Scenario 2: Normal Battery Operation (SoC > min_soc)
        else:
            self._reserve_hold_active = False
            self._cheap_valley_hold_active = False
            self._pv_export_hold_active = False

            # Sub-scenario A: Charging requested by EMHASS (< -20W)
            if p_batt < -20:
                charge_power = int(round(abs(p_batt) / 100.0) * 100)
                if p_grid > 50 and is_cheap:
                    self._is_grid_charging = True
                    self._set_recommended_action(ACTION_FORCE_CHARGE, "mpc_force_charge", charge_power)
                    await self.async_charge_battery(charge_power)
                    self._last_ems_action = f"Ładowanie z sieci ({charge_power}W)"
                    decision_reason = "Plan EMHASS w taniej dolinie cenowej" if enable_price_guard else "Plan EMHASS (pełna autonomia solvera)"
                    self._record_decision(
                        "EMHASS MPC",
                        f"Ładowanie z sieci ({charge_power}W)",
                        decision_reason,
                        {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1)},
                    )
                else:
                    self._is_grid_charging = False
                    self._set_recommended_action(
                        ACTION_SELF_CONSUMPTION,
                        "price_guard_blocked" if (p_grid > 50 and not is_cheap) else "pv_charging",
                        0.0,
                    )
                    await self.inverter.async_self_consumption()
                    if p_grid > 50 and not is_cheap:
                        _LOGGER.warning(
                            "EMS: EMHASS requested grid charge (%dW, p_grid=%.0fW), but blocked by price guard in peak zone! Staying in Auto",
                            charge_power,
                            p_grid,
                        )
                        self._last_ems_action = f"Blokada Szczytu Cenowego (Auto {charge_power}W)"
                        self._record_decision(
                            "Safety Price Guard",
                            f"Blokada Szczytu Cenowego (Auto {charge_power}W)",
                            "EMHASS żądał importu w drogiej strefie taryfowej. Zablokowano ładowanie z sieci.",
                            {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1)},
                        )
                    else:
                        self._last_ems_action = f"Ładowanie z PV (Auto {charge_power}W)"
                        self._record_decision(
                            "Autokonsumpcja PV",
                            f"Ładowanie z PV (Auto {charge_power}W)",
                            "Ładowanie darmową energią ze słońca (p_grid <= 50W)",
                            {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1)},
                        )

            # Sub-scenario B: Arbitrage Export to Grid
            elif p_grid < -50 and p_batt > 50:
                self._is_grid_charging = False
                if not allow_battery_export:
                    self._set_recommended_action(ACTION_SELF_CONSUMPTION, "battery_export_blocked", 0.0)
                    await self.inverter.async_self_consumption()
                    self._last_ems_action = "Blokada Eksportu z Baterii (Auto)"
                    self._record_decision(
                        "Blokada Eksportu",
                        "Autokonsumpcja (Auto)",
                        "Eksport z baterii wyłączony w konfiguracji (Net-Metering / Ochrona Baterii).",
                        {"p_batt": p_batt, "p_grid": p_grid, "soc": round(soc * 100, 1)},
                    )
                else:
                    load_now = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 0.0)
                    export_power = int(round((abs(p_grid) + load_now) / 100.0) * 100)
                    self._set_recommended_action(ACTION_FORCE_DISCHARGE, "mpc_force_discharge", export_power)
                    await self.async_export_to_grid(export_power)
                    self._last_ems_action = f"Eksport na sieć ({export_power}W)"
                    self._record_decision(
                        "Arbitraż RCE",
                        f"Eksport na sieć ({export_power}W)",
                        "Planowana sprzedaż energii w szczycie cenowym RCE",
                        {"p_batt": p_batt, "p_grid": p_grid, "export_power": export_power},
                    )

            # Sub-scenario C1: Cheap Valley Battery Preservation (Hold when EMHASS plans 0W in an actual cheap tariff zone)
            elif is_cheap_zone and (-20 <= p_batt <= 20):
                self._is_grid_charging = False
                self._cheap_valley_hold_active = True
                self.import_guard.clear_override()
                self._set_recommended_action(ACTION_HOLD_STANDBY, "cheap_valley_hold", 0.0)
                await self.async_hold_battery()
                self._last_ems_action = "Oszczędzanie Baterii (Standby)"
                self._record_decision(
                    "EMHASS MPC",
                    "Standby (Zamrożenie)",
                    "Tania strefa cenowa i plan EMHASS 0W – zachowanie energii w baterii na szczyt cenowy.",
                    {"soc": round(soc * 100, 1), "p_batt": p_batt, "p_grid": p_grid},
                )

            # Sub-scenario C2: Intentional PV Export at High RCE (Hold battery so PV surplus exports directly to grid)
            elif (-20 <= p_batt <= 20) and p_grid < -50:
                buy_now = self._buy_prices[0] if self._buy_prices else 0.90
                sell_now = self._sell_prices[0] if self._sell_prices else 0.40
                if sell_now > buy_now and allow_battery_export:
                    if self.import_guard.is_in_cooldown():
                        self._is_grid_charging = False
                        self._pv_export_hold_active = False
                        self._set_recommended_action(ACTION_SELF_CONSUMPTION, "import_guard_cooldown", 0.0)
                        await self.inverter.async_self_consumption()
                        self._last_ems_action = "Strażnik Importu (Wymuszono Auto)"
                    else:
                        self._is_grid_charging = False
                        self._pv_export_hold_active = True
                        self.import_guard.clear_override()
                        self._set_recommended_action(ACTION_EXPORT_PV, "pv_export_high_rce", 0.0)
                        await self.async_hold_battery()
                        self._last_ems_action = "Eksport PV (Wysokie RCE / Standby)"
                        self._record_decision(
                            "Arbitraż RCE (PV)",
                            "Eksport PV (Standby)",
                            f"Wysoka cena sprzedaży RCE ({sell_now:.2f} > zakup {buy_now:.2f} PLN/kWh) i plan 0W – eksport nadwyżki PV bezpośrednio do sieci.",
                            {"soc": round(soc * 100, 1), "p_batt": p_batt, "p_grid": p_grid, "sell_price": sell_now, "buy_price": buy_now},
                        )
                else:
                    self._is_grid_charging = False
                    self._set_recommended_action(ACTION_SELF_CONSUMPTION, "pv_self_consumption", 0.0)
                    await self.inverter.async_self_consumption()
                    self._last_ems_action = "Autokonsumpcja (Auto)"
                    self._record_decision(
                        "Autokonsumpcja",
                        "Auto",
                        "Nadwyżka PV przy standardowym RCE – autokonsumpcja / ładowanie z PV",
                        {"soc": round(soc * 100, 1), "p_batt": p_batt, "p_grid": p_grid},
                    )

            # Sub-scenario D: Normal Self Consumption (Balance house load from battery/solar)
            else:
                self._is_grid_charging = False
                self._set_recommended_action(ACTION_SELF_CONSUMPTION, "mpc_self_consumption", 0.0)
                await self.inverter.async_self_consumption()
                self._last_ems_action = "Autokonsumpcja (Auto)"
                self._record_decision(
                    "Autokonsumpcja",
                    "Auto",
                    "Normalne pokrywanie potrzeb domu ze słońca i baterii",
                    {"soc": round(soc * 100, 1), "p_batt": p_batt},
                )

        self._notify_coordinator_update()

    def get_decision_economics(self) -> dict[str, Any]:
        """Build transparent price-balance economics explaining the current EMS decision."""
        buy_prices = self._buy_prices[:48] if self._buy_prices else []
        sell_prices = self._sell_prices[:48] if getattr(self, "_sell_prices", None) else []
        if not buy_prices:
            return {}

        buy_now = round(float(buy_prices[0]), 2)
        sell_now = round(float(sell_prices[0]), 2) if sell_prices else None

        start_dt: datetime | None = None
        if self._buy_prices_start_iso:
            try:
                start_dt = datetime.fromisoformat(self._buy_prices_start_iso)
            except (ValueError, TypeError):
                start_dt = None
        if start_dt is None:
            now_loc = dt_util.now()
            start_dt = now_loc.replace(minute=30 if now_loc.minute >= 30 else 0, second=0, microsecond=0)

        min_buy_val = min(buy_prices)
        min_buy_idx = buy_prices.index(min_buy_val)
        max_buy_val = max(buy_prices)
        max_buy_idx = buy_prices.index(max_buy_val)
        is_flat_window = (max_buy_val - min_buy_val) < 0.01

        # If the 24h window is flat (e.g. G12w/G13 weekend), search across the full 48h horizon
        if is_flat_window and len(self._buy_prices) > len(buy_prices):
            full_max_val = max(self._buy_prices)
            if (full_max_val - min_buy_val) >= 0.01:
                max_buy_val = full_max_val
                max_buy_idx = self._buy_prices.index(full_max_val)
                is_flat_window = False

        min_buy_time = (start_dt + timedelta(minutes=30 * min_buy_idx)).strftime("%H:%M")
        max_buy_dt = start_dt + timedelta(minutes=30 * max_buy_idx)
        max_buy_time = max_buy_dt.strftime("%H:%M")
        day_diff = (max_buy_dt.date() - start_dt.date()).days
        _days_pl = ("pon.", "wt.", "śr.", "czw.", "pt.", "sob.", "nd.")
        _days_en = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
        if day_diff <= 0:
            max_buy_time_pl = max_buy_time
            max_buy_time_en = max_buy_time
        elif day_diff == 1:
            max_buy_time_pl = f"jutro {max_buy_time}"
            max_buy_time_en = f"tomorrow {max_buy_time}"
        else:
            max_buy_time_pl = f"{_days_pl[max_buy_dt.weekday()]} {max_buy_time}"
            max_buy_time_en = f"{_days_en[max_buy_dt.weekday()]} {max_buy_time}"

        ch_eff = 0.90
        dis_eff = 0.90
        deg = 0.15
        rt_eff = ch_eff * dis_eff
        rt_pct = round(rt_eff * 100.0, 1)

        cycle_peak_value = round(max_buy_val * rt_eff - deg, 2)
        valley_breakeven = round((min_buy_val / max(0.5, rt_eff)) + deg, 2)
        arbitrage_net_spread = round(cycle_peak_value - min_buy_val, 2)

        action = str(self._last_ems_action or "")
        soc_pct = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 50.0)
        min_soc_pct = round(self._dynamic_min_soc * 100.0, 0)

        if "Eksport PV" in action and sell_now is not None:
            if sell_now > min_buy_val:
                diff_rebuy = sell_now - min_buy_val
                summary_pl = (
                    f"Sprzedaję PV teraz ({sell_now:.2f} zł), baterię doładuję o {min_buy_time} "
                    f"({min_buy_val:.2f} zł) → +{diff_rebuy:.2f} zł/kWh zysku"
                )
                summary_en = (
                    f"Selling PV now ({sell_now:.2f}), recharging battery at {min_buy_time} "
                    f"({min_buy_val:.2f}) → +{diff_rebuy:.2f}/kWh gain"
                )
            else:
                diff_buy = sell_now - buy_now
                summary_pl = (
                    f"Sprzedaż PV teraz ({sell_now:.2f} zł) wyższa niż zakup ({buy_now:.2f} zł) "
                    f"→ {diff_buy:+.2f} zł/kWh"
                )
                summary_en = (
                    f"PV export now ({sell_now:.2f}) beats grid buy ({buy_now:.2f}) "
                    f"→ {diff_buy:+.2f}/kWh"
                )
        elif "Ładowanie z sieci" in action or "Odbudowa Rezerwy z sieci" in action:
            if is_flat_window:
                summary_pl = f"Ładuję baterię z sieci ({buy_now:.2f} zł) – płaska taryfa w oknie 48h"
                summary_en = f"Charging from grid ({buy_now:.2f}) – flat tariff across 48h"
            else:
                net_gain = cycle_peak_value - buy_now
                summary_pl = (
                    f"Ładuję tanio teraz ({buy_now:.2f} zł) przed szczytem {max_buy_time_pl} "
                    f"({max_buy_val:.2f} zł) → {net_gain:+.2f} zł/kWh po stratach"
                )
                summary_en = (
                    f"Charging cheap now ({buy_now:.2f}) before {max_buy_time_en} peak "
                    f"({max_buy_val:.2f}) → {net_gain:+.2f}/kWh net"
                )
        elif "Oszczędzanie Baterii" in action:
            if is_flat_window:
                summary_pl = (
                    f"Dom z taniej sieci ({buy_now:.2f} zł), bateria w gotowości "
                    f"(płaska taryfa w oknie 48h)"
                )
                summary_en = (
                    f"House on cheap grid ({buy_now:.2f}), battery on standby "
                    f"(flat tariff across 48h)"
                )
            else:
                summary_pl = (
                    f"Dom z taniej sieci ({buy_now:.2f} zł), bateria zachowana na szczyt "
                    f"{max_buy_time_pl} ({max_buy_val:.2f} zł)"
                )
                summary_en = (
                    f"House on cheap grid ({buy_now:.2f}), battery saved for "
                    f"{max_buy_time_en} peak ({max_buy_val:.2f})"
                )
        elif "Ochrona Rezerwy" in action:
            if soc_pct < min_soc_pct - 0.5:
                summary_pl = (
                    f"Bateria poniżej rezerwy ({soc_pct:.0f}% < {min_soc_pct:.0f}%) – "
                    f"czekam na tańszy prąd o {min_buy_time} ({min_buy_val:.2f} zł)"
                )
                summary_en = (
                    f"Below reserve ({soc_pct:.0f}% < {min_soc_pct:.0f}%) – "
                    f"waiting for cheaper grid at {min_buy_time} ({min_buy_val:.2f})"
                )
            else:
                summary_pl = (
                    f"Ochrona rezerwy ({soc_pct:.0f}%) – najtańsze doładowanie o "
                    f"{min_buy_time} ({min_buy_val:.2f} zł)"
                )
                summary_en = (
                    f"Reserve protected ({soc_pct:.0f}%) – cheapest recharge at "
                    f"{min_buy_time} ({min_buy_val:.2f})"
                )
        elif "Eksport na sieć" in action and sell_now is not None:
            net_exp = sell_now * dis_eff - deg - (min_buy_val / max(0.5, ch_eff))
            summary_pl = (
                f"Sprzedaję z baterii ({sell_now:.2f} zł), odkup o {min_buy_time} "
                f"({min_buy_val:.2f} zł) → {net_exp:+.2f} zł/kWh po stratach"
            )
            summary_en = (
                f"Exporting from battery ({sell_now:.2f}), rebuy at {min_buy_time} "
                f"({min_buy_val:.2f}) → {net_exp:+.2f}/kWh net"
            )
        elif "Ładowanie z PV" in action:
            sell_str = f"{sell_now:.2f}" if sell_now is not None else "--"
            if is_flat_window:
                summary_pl = f"Magazynuję darmowe PV (płaska taryfa {buy_now:.2f} zł) zamiast eksportu po {sell_str} zł"
                summary_en = f"Storing free PV (flat tariff {buy_now:.2f}) instead of exporting at {sell_str}"
            else:
                summary_pl = (
                    f"Magazynuję darmowe PV na szczyt {max_buy_time_pl} ({max_buy_val:.2f} zł) "
                    f"zamiast eksportu po {sell_str} zł"
                )
                summary_en = (
                    f"Storing free PV for {max_buy_time_en} peak ({max_buy_val:.2f}) "
                    f"instead of exporting at {sell_str}"
                )
        else:
            summary_pl = f"Dom z baterii/PV – unikasz zakupu z sieci po {buy_now:.2f} zł/kWh"
            summary_en = f"House on battery/PV – avoiding grid import at {buy_now:.2f}/kWh"

        return {
            "buy_now": buy_now,
            "sell_now": sell_now,
            "min_buy_24h": round(float(min_buy_val), 2),
            "min_buy_time": min_buy_time,
            "max_buy_24h": round(float(max_buy_val), 2),
            "max_buy_time": max_buy_time,
            "max_buy_time_pl": max_buy_time_pl,
            "max_buy_time_en": max_buy_time_en,
            "is_flat_window": is_flat_window,
            "rt_efficiency_pct": rt_pct,
            "degradation_cost": deg,
            "cycle_peak_value": cycle_peak_value,
            "valley_breakeven": valley_breakeven,
            "arbitrage_net_spread": arbitrage_net_spread,
            "summary_pl": summary_pl,
            "summary_en": summary_en,
        }

    def _notify_coordinator_update(self) -> None:
        """Notify all HA entities and cards of the updated state without disrupting timers."""
        self.data = {
            "operation_mode": self.operation_mode,
            "last_action": self._last_ems_action,
            "target_power": self._target_power,
            "dynamic_min_soc": self._dynamic_min_soc,
            "season": self.current_season,
            "import_guard_enabled": self.import_guard.enabled,
            "reserve_hold_active": self._reserve_hold_active,
            "cheap_valley_hold_active": self._cheap_valley_hold_active,
            "pv_export_hold_active": self._pv_export_hold_active,
            "is_grid_charging": self._is_grid_charging,
            "last_mpc_run": self._last_mpc_success.isoformat() if self._last_mpc_success else None,
            "pv_forecast": self._pv_forecast,
            "pv_forecast_source": self._pv_forecast_source,
            "load_forecast": self._load_forecast,
            "load_forecast_source": self._load_forecast_source,
            "active_cost_function": self._active_cost_function,
            "energy_ledger": self.get_energy_snapshot(),
        }
        self.async_update_listeners()

    async def _async_energy_ledger_tick(self, _now: Any) -> None:
        """Periodic factual Energy Ledger accounting tick (no HAL writes)."""
        now = dt_util.now()
        prev = self._energy_last_tick
        self._energy_last_tick = now
        if prev is None:
            return

        dt_h = max(0.0, min((now - prev).total_seconds() / 3600.0, 0.1))
        if dt_h <= 0.0:
            return

        quality_status = "valid"
        if not self._buy_prices:
            quality_status = "waiting_prices"
            buy_now = 0.0
            sell_now = 0.0
            is_cheap_zone = False
        else:
            buy_now = float(self._buy_prices[0])
            sell_now = float(self._sell_prices[0]) if self._sell_prices else buy_now
            horizon = [float(p) for p in self._buy_prices[:48]]
            min_p = min(horizon)
            max_p = max(horizon)
            if max_p - min_p <= 0.02:
                is_cheap_zone = True
            else:
                is_cheap_zone = buy_now <= (min_p + 0.25 * (max_p - min_p))

        load_kw = max(0.0, self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), 0.0) / 1000.0)
        pv_kw = max(0.0, self._get_power_w(self.config.get(CONF_SENSOR_PV_POWER), 0.0) / 1000.0)
        raw_batt_kw = self._get_power_w(self.config.get(CONF_SENSOR_BATTERY_POWER), 0.0) / 1000.0
        batt_kw = -raw_batt_kw if self.config.get(CONF_INVERT_BATTERY_POWER, DEFAULT_INVERT_BATTERY_POWER) else raw_batt_kw
        batt_dis_kw = max(0.0, batt_kw)

        grid_sensor = self.config.get(CONF_SENSOR_GRID_IMPORT)
        grid_state = self.hass.states.get(grid_sensor) if grid_sensor else None
        grid_w = power_state_to_watts(grid_state, None) if grid_state is not None else None
        if grid_w is not None:
            p_grid_kw = grid_w / 1000.0
            if self.config.get(CONF_INVERT_GRID_IMPORT, DEFAULT_INVERT_GRID_IMPORT):
                p_grid_kw = -p_grid_kw
        else:
            if not self.config.get(CONF_SENSOR_LOAD_POWER) or not self.config.get(CONF_SENSOR_PV_POWER):
                quality_status = "missing_inputs"
            p_grid_kw = load_kw - pv_kw - batt_kw

        grid_import_kw = max(0.0, p_grid_kw)
        grid_export_kw = max(0.0, -p_grid_kw)

        grid_connected = True
        offgrid_sensor = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        if offgrid_sensor:
            state = self.hass.states.get(offgrid_sensor)
            if state is None or state.state in ("unknown", "unavailable"):
                quality_status = "missing_inputs"
            else:
                raw_state = str(state.state).lower()
                invert_offgrid = bool(self.config.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR))
                is_offgrid = (raw_state in ("off", "false", "0")) if invert_offgrid else (raw_state in ("on", "true", "1"))
                grid_connected = not is_offgrid

        sample = EnergyLedgerSample(
            ts=now,
            dt_h=dt_h,
            grid_import_kw=grid_import_kw,
            grid_export_kw=grid_export_kw,
            battery_discharge_kw=batt_dis_kw,
            buy_price=buy_now,
            sell_price=sell_now,
            is_cheap_zone=is_cheap_zone,
            grid_connected=grid_connected,
            quality_status=quality_status,
        )
        self.energy_ledger.set_mode(self.observer_only_mode)
        changed = await self.energy_ledger.async_record_tick(sample)
        if changed:
            self._energy_snapshot = self.energy_ledger.snapshot()
            self._notify_coordinator_update()

    def get_energy_snapshot(self) -> dict[str, Any]:
        """Return current Energy Ledger snapshot for sensors/cards."""
        if not self._energy_snapshot:
            self._energy_snapshot = self.energy_ledger.snapshot()
        return dict(self._energy_snapshot)

    async def _async_on_ha_stop(self, _event: Any) -> None:
        """Persist ledger state on Home Assistant shutdown/restart."""
        await self.async_shutdown()

    async def async_shutdown(self) -> None:
        """Persist coordinator-owned long-lived state."""
        await self.energy_ledger.async_shutdown()


    async def _async_on_schedule_entity_change(self, event: Any) -> None:
        """React immediately when calendar, sensor, or helper changes (event added/edited/removed)."""
        _LOGGER.info("Coordinator: Schedule entity state changed. Re-evaluating archetypes...")
        changed = await self.async_refresh_schedule()
        if changed:
            _LOGGER.info(
                "Coordinator: Schedule archetype changed (Today: %s, Tomorrow: %s). Triggering immediate MPC recalculation.",
                self._schedule_today.archetype if self._schedule_today else "None",
                self._schedule_tomorrow.archetype if self._schedule_tomorrow else "None",
            )
            self._spawn(self.async_run_mpc())

    def _is_offgrid_now(self) -> bool:
        """Return True if the configured off-grid sensor currently reports grid loss."""
        offgrid_sensor = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        if not offgrid_sensor:
            return False
        st = self.hass.states.get(offgrid_sensor)
        if not st or st.state in ("unknown", "unavailable"):
            return False
        raw = str(st.state).lower()
        if bool(self.config.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR)):
            return raw in ("off", "false", "0")
        return raw in ("on", "true", "1")

    async def _async_import_guard_self_consumption(self) -> bool:
        """Run ImportGuard self-consumption under inverter lock, skipped when off-grid."""
        async with self._inverter_lock:
            if (
                self._unloaded
                or not self.import_guard.enabled
                or (
                    self._get_float_state(self.config.get(CONF_SENSOR_SOC), 0.0)
                    <= (self._dynamic_min_soc * 100.0)
                )
                or self.operation_mode != OPERATION_MODE_AUTO
                or self._reserve_hold_active
                or self._cheap_valley_hold_active
                or self._is_grid_charging
                or self.observer_only_mode
                or self._is_offgrid_now()
            ):
                _LOGGER.info("ImportGuard: stale task (mode/hold/charge/observer/off-grid/unload changed), skipping self-consumption write.")
                self.import_guard.clear_override()
                return False
            await self.inverter.async_self_consumption()
            return True

    def _evaluate_import_guard(self, import_w: float, now_ts: float | None = None) -> bool:
        """Evaluate ImportGuard with separated standby flags, manual-mode suppression, and C2 economic gate."""
        if self.operation_mode != OPERATION_MODE_AUTO or getattr(self, "observer_only_mode", False):
            self.import_guard._breach_since = None
            return False

        soc_pct = self._get_float_state(self.config.get(CONF_SENSOR_SOC), 0.0)
        min_soc_pct = self._dynamic_min_soc * 100.0
        p_batt = self._get_float_state("sensor.p_batt_forecast", 0.0)

        buy_now = float(self._buy_prices[0]) if self._buy_prices else None
        valley_breakeven: float | None = None
        if self._buy_prices:
            min_buy = min(self._buy_prices[:48])
            valley_breakeven = (min_buy / ROUND_TRIP_EFFICIENCY) + LCOS_PLN_PER_KWH

        triggered = self.import_guard.check_and_enforce(
            current_import_w=import_w,
            battery_soc_pct=soc_pct,
            min_soc_pct=min_soc_pct,
            p_batt_forecast=p_batt,
            reserve_hold_active=self._reserve_hold_active,
            is_grid_charging=self._is_grid_charging,
            cheap_valley_hold_active=self._cheap_valley_hold_active,
            pv_export_hold_active=self._pv_export_hold_active,
            buy_price_now=buy_now,
            valley_breakeven_price=valley_breakeven,
            now_ts=now_ts,
        )
        if triggered:
            self._pv_export_hold_active = False
            self._set_recommended_action(ACTION_SELF_CONSUMPTION, "import_guard", 0.0)
            self._last_ems_action = "Strażnik Importu (Wymuszono Auto)"
            self._record_decision(
                "Strażnik Importu",
                "Wymuszono Auto",
                f"Import z sieci ({import_w:.0f}W) przekroczył próg ({self.import_guard.threshold:.0f}W przez >={self.import_guard.duration}s) przy baterii {soc_pct:.1f}%. Wymuszenie autokonsumpcji.",
                {"import_w": import_w, "soc": soc_pct, "duration_s": self.import_guard.duration},
            )
            self._notify_coordinator_update()
        return triggered

    def _apply_grid_import_sign(self, value: float | None) -> float | None:
        """Normalize grid import power sign so positive values always mean import from grid."""
        if value is None:
            return None
        if self.config.get(CONF_INVERT_GRID_IMPORT, DEFAULT_INVERT_GRID_IMPORT):
            return -value if value != 0.0 else 0.0
        return value

    @callback
    def _async_on_import_change(self, event: Any) -> None:
        """Rapid event callback for Strażnik Importu."""
        if self._config_error is not None or self.observer_only_mode:
            return

        new_state = event.data.get("new_state")
        if not new_state:
            return
        raw_import_w = power_state_to_watts(new_state, None)
        if raw_import_w is None:
            return
        import_w = self._apply_grid_import_sign(raw_import_w)

        if import_w is not None:
            self._evaluate_import_guard(import_w)

    def get_diagnostics_data(self) -> dict[str, Any]:
        """Compile a comprehensive diagnostic report for troubleshooting without disk/DB overhead."""
        soc = self._get_float_state(self.config.get(CONF_SENSOR_SOC), None)
        pv_now = self._get_power_w(self.config.get(CONF_SENSOR_PV_POWER), None)
        load_now = self._get_power_w(self.config.get(CONF_SENSOR_LOAD_POWER), None)
        grid_import_now = self._apply_grid_import_sign(
            self._get_power_w(self.config.get(CONF_SENSOR_GRID_IMPORT), None)
        )
        outside_temp = self._get_float_state(self.config.get(CONF_OUTSIDE_TEMP_ENTITY), None)

        # Redacted config (mask tokens/passwords)
        safe_config: dict[str, Any] = {}
        for k, v in self.config.items():
            if any(secret_term in k.lower() for secret_term in ("token", "password", "secret", "key")):
                safe_config[k] = "***REDACTED***" if v else None
            else:
                safe_config[k] = v

        # 1. Semantic Entity Contracts & Deep Domain Validation
        entities_health = validate_all_entities(self.hass, self.config)

        # 2. Inverter Readback State (Control Entities in HA — all 6 inverter drivers)
        inverter_ctrl_keys = [
            # GoodWe
            (CONF_SELECT_EMS_MODE, "Tryb EMS (GoodWe)"),
            (CONF_SELECT_INVERTER_MODE, "Tryb Inwertera (GoodWe)"),
            (CONF_NUMBER_EMS_POWER_LIMIT, "Limit Mocy EMS (GoodWe)"),
            (CONF_NUMBER_EXPORT_LIMIT, "Limit Eksportu (GoodWe)"),
            # Deye / SunSynk
            (CONF_DEYE_SELECT_WORK_MODE, "Tryb Pracy (Deye)"),
            (CONF_DEYE_SWITCH_GRID_CHARGE, "Ładowanie z sieci (Deye)"),
            (CONF_DEYE_SWITCH_SELL_SOLAR, "Sprzedaż energii (Deye)"),
            (CONF_DEYE_NUMBER_CHARGE_CURRENT, "Prąd ładowania z sieci (Deye)"),
            (CONF_DEYE_NUMBER_DISCHARGE_CURRENT, "Prąd rozładowania (Deye)"),
            (CONF_DEYE_NUMBER_TOU_SOC, "Time of Use SOC (Deye)"),
            (CONF_DEYE_SENSOR_BATTERY_VOLTAGE, "Napięcie baterii (Deye)"),
            # Hoymiles
            (CONF_HOYMILES_SELECT_EMS_MODE, "Tryb EMS (Hoymiles)"),
            (CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER, "Max moc ładowania (Hoymiles)"),
            (CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER, "Max moc rozładowania (Hoymiles)"),
            (CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC, "Force Charge SOC (Hoymiles)"),
            (CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC, "Force Discharge SOC (Hoymiles)"),
            (CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC, "Self-Use Reserve SOC (Hoymiles)"),
            # Sofar
            (CONF_SOFAR_SELECT_WORK_MODE, "Tryb Pracy (Sofar)"),
            (CONF_SOFAR_NUMBER_CHARGE_POWER, "Moc Ładowania (Sofar)"),
            (CONF_SOFAR_NUMBER_DISCHARGE_POWER, "Moc Rozładowania (Sofar)"),
            (CONF_SOFAR_BUTTON_COMMIT, "Zatwierdzenie Passive Mode (Sofar)"),
            # FoxESS
            (CONF_FOXESS_SELECT_WORK_MODE, "Tryb Pracy (FoxESS)"),
            (CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER, "Moc Ładowania Wymuszonego (FoxESS)"),
            (CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER, "Moc Rozładowania Wymuszonego (FoxESS)"),
            (CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT, "Limit Mocy Eksportu (FoxESS)"),
            (CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID, "Min SoC On-Grid (FoxESS)"),
            (CONF_FOXESS_NUMBER_MIN_SOC, "Min SoC (FoxESS)"),
            (CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT, "Max prąd ładowania (FoxESS)"),
            # SolaX
            (CONF_SOLAX_SELECT_CHARGER_USE_MODE, "Tryb ładowarki (SolaX)"),
            (CONF_SOLAX_SELECT_MANUAL_MODE, "Tryb ręczny (SolaX)"),
            (CONF_SOLAX_NUMBER_CHARGE_CURRENT, "Prąd ładowania (SolaX)"),
            (CONF_SOLAX_NUMBER_DISCHARGE_CURRENT, "Prąd rozładowania (SolaX)"),
            (CONF_SOLAX_SENSOR_BATTERY_VOLTAGE, "Napięcie baterii (SolaX)"),
        ]
        inverter_readback: dict[str, Any] = {}
        for conf_key, label in inverter_ctrl_keys:
            ent_id = self.config.get(conf_key)
            if not ent_id:
                continue
            st = self.hass.states.get(ent_id)
            if st is None:
                inverter_readback[ent_id] = {
                    "label": label,
                    "status": "NOT_FOUND",
                    "state": None,
                    "issue": f"Encja sterująca {ent_id} nie istnieje w Home Assistant!",
                }
            else:
                st_attrs = st.attributes if isinstance(st.attributes, dict) else {}
                entry: dict[str, Any] = {
                    "label": label,
                    "status": "OK",
                    "state": st.state,
                    "last_updated": st.last_updated.isoformat() if st.last_updated else None,
                }
                if st_attrs.get("unit_of_measurement") is not None:
                    entry["unit"] = st_attrs.get("unit_of_measurement")
                if st_attrs.get("min") is not None:
                    entry["min"] = st_attrs.get("min")
                if st_attrs.get("max") is not None:
                    entry["max"] = st_attrs.get("max")
                if isinstance(st_attrs.get("options"), list):
                    entry["options"] = st_attrs.get("options")[:12]
                inverter_readback[ent_id] = entry

        # 3. EMHASS Status & Errors
        last_emhass_err = getattr(self.emhass, "_last_error", None)

        def _vec_stats(vec: list[float] | None) -> dict[str, Any] | None:
            if not vec:
                return None
            vals = [float(v) for v in vec if v is not None]
            if not vals:
                return None
            return {
                "count": len(vals),
                "min": round(min(vals), 2),
                "max": round(max(vals), 2),
                "avg": round(sum(vals) / len(vals), 2),
            }

        payload_summary = None
        if self._last_mpc_payload:
            payload_summary = {
                "soc_init": self._last_mpc_payload.get("soc_init"),
                "soc_final": self._last_mpc_payload.get("soc_final"),
                "min_soc": self._last_mpc_payload.get("battery_minimum_state_of_charge"),
                "costfun": self._last_mpc_payload.get("costfun"),
                "pv_forecast_stats": _vec_stats(self._last_mpc_payload.get("pv_power_forecast")),
                "load_forecast_stats": _vec_stats(self._last_mpc_payload.get("load_power_forecast")),
                "buy_price_stats": _vec_stats(self._last_mpc_payload.get("load_cost_forecast")),
                "sell_price_stats": _vec_stats(self._last_mpc_payload.get("prod_price_forecast")),
            }

        # 3b. Detect EMHASS set_use_battery=false misconfiguration
        pv_fc_st = self.hass.states.get("sensor.p_pv_forecast")
        batt_fc_st = self.hass.states.get("sensor.p_batt_forecast")
        pv_fc_ok = bool(pv_fc_st and isinstance(pv_fc_st.attributes, dict) and pv_fc_st.attributes.get("forecasts"))
        batt_fc_ok = bool(batt_fc_st and isinstance(batt_fc_st.attributes, dict) and batt_fc_st.attributes.get("battery_scheduled_power"))
        if self._last_mpc_success is not None and pv_fc_ok and not batt_fc_ok:
            entities_health["emhass_battery_forecast"] = {
                "label": "EMHASS Battery Forecast (p_batt_forecast)",
                "entity_id": "sensor.p_batt_forecast",
                "status": "error",
                "value": batt_fc_st.state if batt_fc_st else "missing",
                "issue": "EMHASS publikuje prognozę PV, ale brak prognozy baterii (battery_scheduled_power). Sprawdź, czy w konfiguracji dodatku EMHASS ustawiono set_use_battery: true.",
            }

        # 4. Recent Logs
        recent_logs = list(self._log_handler.buffer) if hasattr(self, "_log_handler") else []

        # 5. EMHASS Forecast Plan Summary (max charge/discharge/grid import W, kWh totals, SoC range)
        plan_summary: dict[str, Any] = {}
        try:
            step_hours = max(0.05, float(self.config.get(CONF_STEP_MINUTES, DEFAULT_STEP_MINUTES)) / 60.0)
            optim_st = self.hass.states.get("sensor.optim_status")
            if optim_st:
                plan_summary["optim_status"] = optim_st.state

            grid_fc_st = self.hass.states.get("sensor.p_grid_forecast")
            soc_fc_st = self.hass.states.get("sensor.soc_batt_forecast")

            batt_rows = (
                batt_fc_st.attributes.get("battery_scheduled_power")
                if batt_fc_st and isinstance(batt_fc_st.attributes, dict)
                else None
            )
            grid_rows = (
                grid_fc_st.attributes.get("forecasts")
                if grid_fc_st and isinstance(grid_fc_st.attributes, dict)
                else None
            )
            soc_rows = (
                soc_fc_st.attributes.get("battery_scheduled_soc")
                if soc_fc_st and isinstance(soc_fc_st.attributes, dict)
                else None
            )
            if isinstance(batt_rows, list) and batt_rows:
                b_vals = []
                for row in batt_rows:
                    if isinstance(row, dict) and "p_batt_forecast" in row:
                        try:
                            b_vals.append(float(row["p_batt_forecast"]))
                        except (ValueError, TypeError):
                            pass
                if b_vals:
                    plan_summary["slots"] = len(b_vals)
                    plan_summary["step_min"] = int(round(step_hours * 60))
                    plan_summary["max_charge_w"] = round(max(0.0, -min(b_vals)), 0)
                    plan_summary["max_discharge_w"] = round(max(0.0, max(b_vals)), 0)
                    plan_summary["charge_kwh"] = round(sum(max(0.0, -v) for v in b_vals) * step_hours / 1000.0, 2)
                    plan_summary["discharge_kwh"] = round(sum(max(0.0, v) for v in b_vals) * step_hours / 1000.0, 2)
            if isinstance(grid_rows, list) and grid_rows:
                g_vals = []
                for row in grid_rows:
                    if isinstance(row, dict) and "p_grid_forecast" in row:
                        try:
                            g_vals.append(float(row["p_grid_forecast"]))
                        except (ValueError, TypeError):
                            pass
                if g_vals:
                    plan_summary["max_grid_import_w"] = round(max(0.0, max(g_vals)), 0)
                    plan_summary["grid_import_kwh"] = round(sum(max(0.0, v) for v in g_vals) * step_hours / 1000.0, 2)
                    plan_summary["grid_export_kwh"] = round(sum(max(0.0, -v) for v in g_vals) * step_hours / 1000.0, 2)
            if isinstance(soc_rows, list) and soc_rows:
                s_vals = []
                for row in soc_rows:
                    if isinstance(row, dict) and "soc_batt_forecast" in row:
                        try:
                            s_vals.append(float(row["soc_batt_forecast"]))
                        except (ValueError, TypeError):
                            pass
                if s_vals:
                    plan_summary["min_soc_pct"] = round(min(s_vals), 1)
                    plan_summary["max_soc_pct"] = round(max(s_vals), 1)
        except Exception:  # noqa: BLE001
            pass

        # 6. Off-Grid Diagnostics (polarity + flapping counter)
        offgrid_ent = self.config.get(CONF_BINARY_SENSOR_OFFGRID)
        invert_offgrid = bool(self.config.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR))
        offgrid_raw = None
        offgrid_active = False
        if offgrid_ent:
            og_st = self.hass.states.get(offgrid_ent)
            if og_st:
                offgrid_raw = og_st.state
                if offgrid_raw not in ("unknown", "unavailable"):
                    rs = str(offgrid_raw).lower()
                    offgrid_active = (rs in ("off", "false", "0")) if invert_offgrid else (rs in ("on", "true", "1"))
        offgrid_events_in_log = sum(
            1 for entry in recent_logs
            if isinstance(entry, dict) and "grid loss detected" in str(entry.get("message", "")).lower()
        )
        offgrid_diagnostics = {
            "entity_id": offgrid_ent,
            "raw_state": offgrid_raw,
            "invert": invert_offgrid,
            "is_offgrid": offgrid_active,
            "events_in_log_buffer": offgrid_events_in_log,
        }

        # 7. Compact Secret-Free Config Summary (safe to expose in sensor attributes & support paste)
        inv_type = str(self.config.get(CONF_INVERTER_TYPE, "goodwe")).lower()
        config_summary: dict[str, Any] = {
            "inverter_type": inv_type,
            "observer_only_mode": bool(self.observer_only_mode),
            "tariff_mode": self._tariff_mode,
            "sell_price_mode": self.config.get(CONF_SELL_PRICE_MODE, "pse_rce"),
            "cost_function": self.config.get(CONF_COST_FUNCTION, DEFAULT_COST_FUNCTION),
            "base_min_soc_pct": round(float(self.config.get(CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC)) * 100, 1),
            "winter_min_soc_pct": round(float(self.config.get(CONF_WINTER_MIN_SOC, DEFAULT_WINTER_MIN_SOC)) * 100, 1),
            "allow_battery_export": bool(self.config.get(CONF_ALLOW_BATTERY_EXPORT, DEFAULT_ALLOW_BATTERY_EXPORT)),
            "enable_price_guard": bool(self.config.get(CONF_ENABLE_PRICE_GUARD, DEFAULT_ENABLE_PRICE_GUARD)),
            "invert_battery_power": bool(self.config.get(CONF_INVERT_BATTERY_POWER, DEFAULT_INVERT_BATTERY_POWER)),
            "invert_grid_import": bool(self.config.get(CONF_INVERT_GRID_IMPORT, DEFAULT_INVERT_GRID_IMPORT)),
            "binary_sensor_offgrid": offgrid_ent,
            "invert_offgrid_sensor": invert_offgrid,
        }
        if inv_type == "deye":
            config_summary["deye_hold_mode"] = self.config.get(CONF_DEYE_HOLD_MODE, DEFAULT_DEYE_HOLD_MODE)
            config_summary["deye_max_grid_charge_current"] = self.config.get(CONF_DEYE_MAX_GRID_CHARGE_CURRENT)
            config_summary["deye_max_discharge_current"] = self.config.get(CONF_DEYE_MAX_DISCHARGE_CURRENT)
            config_summary["deye_nominal_voltage"] = self.config.get(
                CONF_DEYE_BATTERY_NOMINAL_VOLTAGE, DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE
            )

        # 8. Automatic Support Trap Checks (distilled from real historical support cases)
        auto_checks: list[dict[str, str]] = []
        if self.observer_only_mode:
            auto_checks.append({
                "id": "observer_mode_active",
                "severity": "info",
                "detail": "Tryb Obserwatora aktywny — EMS nie wysyła komend zapisu do falownika.",
            })
        if offgrid_events_in_log >= 3:
            auto_checks.append({
                "id": "offgrid_flapping",
                "severity": "error",
                "detail": f"Sensor Off-Grid ({offgrid_ent}) wyzwolił zanik sieci {offgrid_events_in_log}x w buforze logów — sprawdź stabilność komunikacji falownika, fazy AC lub polaryzację sensora.",
            })
        if any(isinstance(v, str) and "deye_energy_manager" in v.lower() for v in self.config.values()):
            auto_checks.append({
                "id": "deye_dem_conflict",
                "severity": "error",
                "detail": "Wykryto encję Deye Energy Manager (DEM) — równoległe sterowanie DEM powoduje konflikty rejestrów. Użyj natywnych encji Modbus/Solarman.",
            })
        if inv_type == "deye":
            if config_summary.get("deye_hold_mode") == DEYE_HOLD_MODE_DISCHARGE_CURRENT:
                auto_checks.append({
                    "id": "deye_legacy_0a_hold",
                    "severity": "warning",
                    "detail": "Deye używa trybu HOLD Legacy (0A). Dla domów na EPS/LOAD zalecany jest tryb Time of Use SOC.",
                })
            raw_cap_a = config_summary.get("deye_max_grid_charge_current")
            try:
                cap_a = float(raw_cap_a) if raw_cap_a not in (None, "") else 0.0
            except (ValueError, TypeError):
                cap_a = 0.0
            max_plan_chg = float(plan_summary.get("max_charge_w") or 0.0)
            max_plan_imp = float(plan_summary.get("max_grid_import_w") or 0.0)
            nom_v = float(config_summary.get("deye_nominal_voltage") or DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE)
            if cap_a > 0 and max_plan_chg > (cap_a * nom_v * 1.15):
                auto_checks.append({
                    "id": "deye_emhass_charge_mismatch",
                    "severity": "warning",
                    "detail": f"EMHASS planuje ładowanie do {int(max_plan_chg)}W, a limit Deye to {cap_a:.0f}A (~{int(cap_a * nom_v)}W) — obniż battery_charge_power_max w EMHASS, aby solver zachował zapas.",
                })
            elif cap_a <= 0 and max_plan_imp >= 9000:
                auto_checks.append({
                    "id": "deye_high_grid_import_unbounded",
                    "severity": "warning",
                    "detail": f"Brak limitu prądu ładowania z sieci Deye (auto), a planowany pobór z sieci sięga {int(max_plan_imp)}W — sprawdź bezpieczniki AC i Grid Peak Shaving.",
                })
            tou_ent = self.config.get(CONF_DEYE_NUMBER_TOU_SOC)
            if tou_ent and tou_ent in inverter_readback:
                try:
                    tou_val = float(inverter_readback[tou_ent].get("state"))
                    if tou_val >= 99.0 and "Autokonsumpcja" in str(self._last_ems_action):
                        auto_checks.append({
                            "id": "deye_tou_soc_stuck_100",
                            "severity": "warning",
                            "detail": f"ToU SOC ({tou_ent}) wynosi {tou_val:.0f}% podczas trybu Autokonsumpcji — falownik może blokować rozładowanie baterii na dom.",
                        })
                except (ValueError, TypeError):
                    pass

        if inv_type == "sofar" and not self.config.get(CONF_SOFAR_BUTTON_COMMIT):
            auto_checks.append({
                "id": "sofar_missing_commit_button",
                "severity": "warning",
                "detail": "Sofar G3 wymaga podpięcia przycisku zatwierdzania Passive Mode (button_commit) oraz ustawienia Passive Timeout = Disabled w falowniku.",
            })
        optim_status_raw = plan_summary.get("optim_status")
        if optim_status_raw:
            optim_status_low = str(optim_status_raw).strip().lower()
            if optim_status_low == "optimal (relaxed)":
                auto_checks.append({
                    "id": "emhass_relaxed_optimal",
                    "severity": "warning",
                    "detail": f"EMHASS zwrócił status '{optim_status_raw}' (plan zrelaksowany po przekroczeniu limitu czasu solvera) — rozważ zwiększenie lp_solver_timeout w konfiguracji dodatku EMHASS.",
                })
            elif optim_status_low not in ("optimal", "optymalny", "optimal (incumbent)", "optimal_inaccurate"):
                auto_checks.append({
                    "id": "emhass_non_optimal",
                    "severity": "error",
                    "detail": f"EMHASS zwrócił status solvera '{optim_status_raw}' zamiast Optimal — sprawdź limity mocy/SoC w konfiguracji dodatku EMHASS.",
                })
        if payload_summary and isinstance(payload_summary.get("buy_price_stats"), dict):
            if float(payload_summary["buy_price_stats"].get("max") or 0.0) <= 0.0:
                auto_checks.append({
                    "id": "buy_price_zero",
                    "severity": "error",
                    "detail": "Wektor cen zakupu (buy_price) ma maksimum <= 0 — sprawdź konfigurację taryfy lub encji cen dynamicznych.",
                })
        batt_power_now = self._get_power_w(self.config.get(CONF_SENSOR_BATTERY_POWER), None)
        if batt_power_now is not None and config_summary["invert_battery_power"]:
            batt_power_now = -batt_power_now

        # 8b. Additional Support Checks (readback drift, battery power sign, tariff/day context, 24h mini-timeline)
        from .support_diagnostics import (
            build_plan_timeline,
            build_tariff_day_context,
            check_battery_power_sign,
            check_readback_drift,
        )
        from .tariffs.polish_tariffs import is_free_day

        from collections import deque as _deque
        if not hasattr(self, "_soc_power_samples"):
            self._soc_power_samples = _deque(maxlen=16)
        if soc is not None and batt_power_now is not None:
            now_ts = datetime.now().timestamp()
            if not self._soc_power_samples or (now_ts - self._soc_power_samples[-1][0]) >= 120.0:
                self._soc_power_samples.append((now_ts, float(soc), float(batt_power_now)))

        sign_chk = check_battery_power_sign(list(self._soc_power_samples), config_summary["invert_battery_power"])
        if sign_chk:
            auto_checks.append(sign_chk)
        drift_chk = check_readback_drift(self._last_ems_action, inverter_readback, self.observer_only_mode)
        if drift_chk:
            auto_checks.append(drift_chk)

        tariff_context = build_tariff_day_context(
            now_dt=datetime.now(),
            tariff_mode=self._tariff_mode,
            buy_prices=self._buy_prices,
            sell_prices=self._sell_prices,
            is_free_day_fn=is_free_day,
            schedule_archetype=getattr(getattr(self, "_schedule_today", None), "archetype", None),
        )
        plan_timeline: list[str] = []
        try:
            b_fc_list = []
            s_fc_list = []
            if isinstance(batt_rows, list):
                b_fc_list = [float(r["p_batt_forecast"]) for r in batt_rows if isinstance(r, dict) and "p_batt_forecast" in r]
            if isinstance(soc_rows, list):
                s_fc_list = [float(r["soc_batt_forecast"]) for r in soc_rows if isinstance(r, dict) and "soc_batt_forecast" in r]
            if b_fc_list:
                plan_timeline = build_plan_timeline(
                    p_batt_list=b_fc_list,
                    soc_list=s_fc_list or None,
                    start_dt=datetime.now().replace(minute=0 if datetime.now().minute < 30 else 30, second=0, microsecond=0),
                    dt_hours=step_hours,
                )
        except Exception:  # noqa: BLE001
            pass

        return {
            "version": VERSION,
            "timestamp": datetime.now().isoformat(),
            "operation_mode": self.operation_mode,
            "recommended_action": self._recommended_action,
            "recommended_reason": self._recommended_reason,
            "recommended_power_w": self._recommended_power_w,
            "config_error": self._config_error,
            "config_error_details": self._config_error_details,
            "last_action": self._last_ems_action,
            "target_power_w": self._target_power,
            "current_season": self.current_season,
            "dynamic_min_soc_pct": round(self._dynamic_min_soc * 100, 1),
            "base_min_soc_pct": round(float(self.config.get(CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC)) * 100, 1),
            "reserve_hold_active": self._reserve_hold_active,
            "cheap_valley_hold_active": self._cheap_valley_hold_active,
            "pv_export_hold_active": self._pv_export_hold_active,
            "is_grid_charging": self._is_grid_charging,
            "live_sensors": {
                "battery_soc_pct": soc,
                "battery_power_w": batt_power_now,
                "pv_power_w": pv_now,
                "load_power_w": load_now,
                "grid_import_w": grid_import_now,
                "outside_temp_c": outside_temp,
            },
            "entities_health": entities_health,
            "inverter_readback": inverter_readback,
            "offgrid_diagnostics": offgrid_diagnostics,
            "plan_summary": plan_summary,
            "plan_timeline": plan_timeline,
            "tariff_context": tariff_context,
            "config_summary": config_summary,
            "auto_checks": auto_checks,
            "emhass": {
                "url": self.config.get(CONF_EMHASS_URL, DEFAULT_EMHASS_URL),
                "last_mpc_run": self._last_mpc_run.isoformat() if self._last_mpc_run else None,
                "last_mpc_success": self._last_mpc_success.isoformat() if self._last_mpc_success else None,
                "mpc_in_progress": self._mpc_in_progress,
                "active_cost_function": self._active_cost_function,
                "last_error": last_emhass_err,
                "last_payload_summary": payload_summary,
                "last_payload_sent": self._last_mpc_payload,
            },
            "tariffs": {
                "tariff_mode": self._tariff_mode,
                "current_buy_price": self._buy_prices[0] if self._buy_prices else None,
                "buy_prices_preview_8": self._buy_prices[:8],
                "sell_price_mode": self.config.get(CONF_SELL_PRICE_MODE, "pse_rce"),
                "current_sell_price": self._sell_prices[0] if self._sell_prices else None,
                "sell_prices_preview_8": self._sell_prices[:8],
            },
            "forecasts": {
                "pv_source": self._pv_forecast_source,
                "pv_preview_8": self._pv_forecast[:8],
                "pv_total_steps": len(self._pv_forecast),
                "load_source": self._load_forecast_source,
                "load_preview_8": self._load_forecast[:8],
                "load_total_steps": len(self._load_forecast),
            },
            "guards": {
                "import_guard_enabled": self.import_guard.enabled,
                "import_guard_threshold_w": self.import_guard.threshold,
                "import_guard_duration_s": self.import_guard.duration,
                "import_guard_cooldown_s": self.import_guard.cooldown,
                "import_guard_active_override": self.import_guard.active_override,
                "import_guard_trigger_count": getattr(self.import_guard, "_trigger_count", 0),
            },
            "eeprom_writes": (
                self.inverter.get_write_stats()
                if hasattr(self.inverter, "get_write_stats")
                else {
                    "total_count": self.inverter_write_count,
                    "last_write_entity": getattr(self.inverter, "last_write_entity", None),
                    "last_write_value": getattr(self.inverter, "last_write_value", None),
                    "last_write_time": getattr(self.inverter, "last_write_time", None),
                    "writes_by_entity": getattr(self.inverter, "writes_by_entity", {}),
                    "recent_writes": getattr(self.inverter, "writes_log", []),
                }
            ),
            "recent_decisions": list(self._decision_history),
            "recent_logs": recent_logs,
            "energy_ledger": self.get_energy_snapshot(),
            "configuration": safe_config,
        }

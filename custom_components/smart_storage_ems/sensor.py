"""Sensors for Smart Storage EMS."""

import re
from typing import Any
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ACTION_SELF_CONSUMPTION,
    CONF_ENABLE_EEPROM_COUNTER,
    CONF_INVERT_BATTERY_POWER,
    CONF_SENSOR_BATTERY_POWER,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    DEFAULT_ENABLE_EEPROM_COUNTER,
    DEFAULT_INVERT_BATTERY_POWER,
    DOMAIN,
    RECOMMENDED_ACTIONS,
    VERSION,
)
from .coordinator import SmartStorageCoordinator
from .device import build_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Smart Storage EMS sensors."""
    coordinator: SmartStorageCoordinator = hass.data[DOMAIN][entry.entry_id]

    sensors: list[SensorEntity] = [
        SmartStorageStatusSensor(coordinator, entry),
        SmartStorageRecommendedActionSensor(coordinator, entry),
        SmartStorageTargetPowerSensor(coordinator, entry),
        SmartStorageDynamicMinSocSensor(coordinator, entry),
        SmartStorageSeasonModeSensor(coordinator, entry),
        SmartStoragePvForecastSensor(coordinator, entry),
        SmartStorageLoadForecastSensor(coordinator, entry),
        SmartStorageDiagnosticSensor(coordinator, entry),
        SmartStorageLoadObserverP85Sensor(coordinator, entry),
        SmartStorageScheduleArchetypeSensor(coordinator, entry),
        SmartStorageEnergyNetCostTodaySensor(coordinator, entry),
        SmartStorageEnergyNetCostMonthSensor(coordinator, entry),
        SmartStorageEnergyImportCostMonthSensor(coordinator, entry),
        SmartStorageEnergyExportRevenueMonthSensor(coordinator, entry),
        SmartStorageEnergyAvgBuyPriceMonthSensor(coordinator, entry),
        SmartStorageEnergyCheapImportShareMonthSensor(coordinator, entry),
        SmartStorageEnergyBatteryCyclesMonthSensor(coordinator, entry),
        SmartStorageEnergyCoverageSensor(coordinator, entry),
        SmartStorageEnergyModeSensor(coordinator, entry),
        SmartStorageEnergyQualitySensor(coordinator, entry),
    ]

    config = {**entry.data, **entry.options}
    if config.get(CONF_ENABLE_EEPROM_COUNTER, DEFAULT_ENABLE_EEPROM_COUNTER):
        sensors.append(SmartStorageEepromWritesSensor(coordinator, entry))
    else:
        try:
            from homeassistant.helpers import entity_registry as er
            ent_reg = er.async_get(hass)
            unique_id = f"{entry.entry_id}_inverter_writes"
            entity_id = ent_reg.async_get_entity_id("sensor", DOMAIN, unique_id)
            if entity_id:
                ent_reg.async_remove(entity_id)
        except Exception:
            pass

    async_add_entities(sensors)


_STATUS_PL_TO_EN: dict[str, str] = {
    "Inicjalizacja": "Initializing",
    "Inicjalizacja / Oczekiwanie na MPC": "Initializing / Waiting for MPC",
    "Błąd połączenia / optymalizacji EMHASS": "EMHASS connection / optimization error",
    "Zabezpieczenie Off-Grid (Pauza)": "Off-Grid Protection (Paused)",
    "Ręczny Standby (Hold)": "Manual Standby (Hold)",
    "Ręczne Wymuszone Ładowanie": "Manual Forced Charge",
    "Czysta Autokonsumpcja": "Pure Self-Consumption",
    "Oszczędzanie Baterii (Standby)": "Battery Preservation (Standby)",
    "Oczekiwanie na gotowość encji HA...": "Waiting for HA entities...",
    "Tryb Obserwatora (Tylko Symulacja)": "Observer Mode (Simulation Only)",
    "Tryb Obserwatora (Off-Grid)": "Observer Mode (Off-Grid)",
    "Autokonsumpcja (Auto)": "Self-Consumption (Auto)",
    "Strażnik Importu (Wymuszono Auto)": "Import Guard (Forced Auto)",
}

_STATUS_REGEX_PL_TO_EN: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^Ładowanie z sieci \((\d+W)\)$"), r"Grid Charging (\1)"),
    (re.compile(r"^Blokada Szczytu Cenowego \(Auto (\d+W)\)$"), r"Price Peak Blocked (Auto \1)"),
    (re.compile(r"^Ładowanie z PV \(Auto (\d+W)\)$"), r"PV Charging (Auto \1)"),
    (re.compile(r"^Eksport na sieć \((\d+W)\)$"), r"Grid Export (\1)"),
)


def _localize_status(raw: str, lang: str | None) -> str:
    """Return Polish status on Polish HA installations and English otherwise."""
    if not raw or (lang and lang.lower().startswith("pl")):
        return raw
    if raw in _STATUS_PL_TO_EN:
        return _STATUS_PL_TO_EN[raw]
    for pattern, repl in _STATUS_REGEX_PL_TO_EN:
        if pattern.match(raw):
            return pattern.sub(repl, raw)
    return raw


class SmartStorageStatusSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor reporting active EMS operation state."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_status"
        self._attr_has_entity_name = True
        self._attr_translation_key = "status"
        self._attr_icon = "mdi:battery-sync"

    @property
    def native_value(self) -> str:
        """Return the current EMS state."""
        lang = getattr(getattr(self.hass, "config", None), "language", None) if self.hass else None
        return _localize_status(self.coordinator._last_ems_action, lang)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose active tariff and RCE sell price curves for chart visualization."""
        prices = self.coordinator._buy_prices
        sell_prices = getattr(self.coordinator, "_sell_prices", [])
        return {
            "version": VERSION,
            "config_error": getattr(self.coordinator, "_config_error", None),
            "config_error_details": getattr(self.coordinator, "_config_error_details", None),
            "tariff_mode": self.coordinator._tariff_mode,
            "current_buy_price": prices[0] if prices else None,
            "buy_prices": prices,
            "buy_prices_start_time": self.coordinator._buy_prices_start_iso,
            "sell_price_mode": self.coordinator.config.get("sell_price_mode", "pse_rce"),
            "current_sell_price": sell_prices[0] if sell_prices else None,
            "sell_prices": sell_prices,
            "sell_prices_start_time": getattr(self.coordinator, "_sell_prices_start_iso", self.coordinator._buy_prices_start_iso),
            "cost_function": getattr(self.coordinator, "_active_cost_function", "cost"),
            "configured_cost_function": self.coordinator.config.get("cost_function", "auto"),
            "last_mpc_run": self.coordinator._last_mpc_success.isoformat() if getattr(self.coordinator, "_last_mpc_success", None) else None,
            "decision_economics": self.coordinator.get_decision_economics(),
            "invert_battery_power": bool(
                self.coordinator.config.get(CONF_INVERT_BATTERY_POWER, DEFAULT_INVERT_BATTERY_POWER)
            ),
            "configured_entities": {
                "battery_soc": self.coordinator.config.get(CONF_SENSOR_SOC),
                "pv_power": self.coordinator.config.get(CONF_SENSOR_PV_POWER),
                "load_power": self.coordinator.config.get(CONF_SENSOR_LOAD_POWER),
                "battery_power": self.coordinator.config.get(CONF_SENSOR_BATTERY_POWER),
            },
        }


class SmartStorageRecommendedActionSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Machine-readable enum sensor exposing the recommended EMS action for custom YAML automations."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = RECOMMENDED_ACTIONS

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_recommended_action"
        self._attr_has_entity_name = True
        self._attr_translation_key = "recommended_action"
        self._attr_icon = "mdi:robot-outline"

    @property
    def native_value(self) -> str:
        """Return stable language-independent action code."""
        return getattr(self.coordinator, "_recommended_action", ACTION_SELF_CONSUMPTION)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose reason code, recommended power limit, and observer state."""
        return {
            "reason_code": getattr(self.coordinator, "_recommended_reason", "init"),
            "target_power_w": round(getattr(self.coordinator, "_recommended_power_w", 0.0), 1),
            "observer_mode": getattr(self.coordinator, "observer_only_mode", False),
            "inverter_type": self.coordinator.config.get("inverter_type", "goodwe"),
            "dynamic_min_soc_pct": round(getattr(self.coordinator, "_dynamic_min_soc", 0.15) * 100.0, 1),
        }


class SmartStorageTargetPowerSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor reporting target battery power."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_target_power"
        self._attr_has_entity_name = True
        self._attr_translation_key = "target_power"
        self._attr_native_unit_of_measurement = "W"
        self._attr_device_class = SensorDeviceClass.POWER
        self._attr_icon = "mdi:flash-outline"

    @property
    def native_value(self) -> float:
        """Return the target battery power in Watts."""
        return round(self.coordinator._target_power, 1)


class SmartStorageDynamicMinSocSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor reporting dynamic minimum SoC."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_dynamic_min_soc"
        self._attr_has_entity_name = True
        self._attr_translation_key = "dynamic_min_soc"
        self._attr_native_unit_of_measurement = "%"
        self._attr_device_class = SensorDeviceClass.BATTERY
        self._attr_icon = "mdi:battery-heart-variant"

    @property
    def native_value(self) -> float:
        """Return dynamic min SoC percentage."""
        return round(self.coordinator._dynamic_min_soc * 100.0, 1)


class SmartStorageSeasonModeSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor reporting thermodynamic seasonal mode (lato / zima)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["lato", "zima", "przejsciowy"]

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_seasonal_mode"
        self._attr_has_entity_name = True
        self._attr_translation_key = "seasonal_mode"

    @property
    def native_value(self) -> str:
        """Return the seasonal mode."""
        return self.coordinator.current_season

    @property
    def icon(self) -> str:
        """Dynamic icon depending on seasonal mode."""
        return "mdi:weather-sunny" if self.coordinator.current_season == "lato" else "mdi:snowflake"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Extra audit attributes."""
        return {
            "energy_threshold_kwh": self.coordinator.season_manager.energy_threshold,
            "power_threshold_w": self.coordinator.season_manager.power_threshold,
            "calculated_min_soc_pct": round(self.coordinator._dynamic_min_soc * 100.0, 1),
        }


class SmartStoragePvForecastSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor exposing generated 48h PV forecast array and active source."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_pv_forecast_48h"
        self._attr_has_entity_name = True
        self._attr_translation_key = "pv_forecast_48h"
        self._attr_native_unit_of_measurement = "W"
        self._attr_device_class = SensorDeviceClass.POWER
        self._attr_icon = "mdi:solar-power-variant"

    @property
    def native_value(self) -> float:
        """Return the forecast power for the current slot."""
        pv = self.coordinator._pv_forecast
        return round(pv[0], 0) if pv else 0.0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose full forecast array and source name."""
        return {
            "source": self.coordinator._pv_forecast_source,
            "list": self.coordinator._pv_forecast,
            "horizon_steps": len(self.coordinator._pv_forecast),
        }


class SmartStorageLoadForecastSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Sensor exposing generated 48h house load forecast array and active source."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_load_forecast_48h"
        self._attr_has_entity_name = True
        self._attr_translation_key = "load_forecast_48h"
        self._attr_native_unit_of_measurement = "W"
        self._attr_device_class = SensorDeviceClass.POWER
        self._attr_icon = "mdi:home-lightning-bolt-outline"

    @property
    def native_value(self) -> float:
        """Return the forecast load power for the current slot."""
        load = self.coordinator._load_forecast
        return round(load[0], 0) if load else 400.0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose full forecast array and source name."""
        return {
            "source": self.coordinator._load_forecast_source,
            "list": self.coordinator._load_forecast,
            "horizon_steps": len(self.coordinator._load_forecast),
        }


class SmartStorageDiagnosticSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Diagnostic sensor exposing last EMS decisions and system health."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_diagnostics"
        self._attr_has_entity_name = True
        self._attr_translation_key = "diagnostics"
        self._attr_icon = "mdi:clipboard-pulse-outline"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> str:
        """Return status summary."""
        lang = getattr(getattr(self.hass, "config", None), "language", None) if self.hass else None
        raw = (
            "Inicjalizacja / Oczekiwanie na MPC"
            if getattr(self.coordinator, "_last_mpc_success", None) is None
            else self.coordinator._last_ems_action
        )
        return _localize_status(raw, lang)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose recent decision history and system diagnostic snapshot."""
        diag = self.coordinator.get_diagnostics_data()
        issues = [
            f"{e['label']}: {e['issue']}"
            for e in diag.get("entities_health", {}).values()
            if e.get("issue")
        ]
        return {
            "version": diag.get("version"),
            "ostatnie_decyzje": diag.get("recent_decisions", []),
            "problemy_encji": issues if issues else "Brak uwag (Wszystkie encje OK)",
            "odczyt_falownika": {
                item["label"]: item["state"]
                for item in diag.get("inverter_readback", {}).values()
            },
            "inverter_readback": diag.get("inverter_readback", {}),
            "plan_summary": diag.get("plan_summary", {}),
            "plan_timeline": diag.get("plan_timeline", []),
            "tariff_context": diag.get("tariff_context", {}),
            "offgrid_diagnostics": diag.get("offgrid_diagnostics", {}),
            "config_summary": diag.get("config_summary", {}),
            "auto_checks": diag.get("auto_checks", []),
            "blad_emhass": diag.get("emhass", {}).get("last_error"),
            "zrodlo_prognozy_pv": diag.get("forecasts", {}).get("pv_source"),
            "zrodlo_prognozy_zuzycia": diag.get("forecasts", {}).get("load_source"),
            "taryfa": diag.get("tariffs", {}).get("tariff_mode"),
            "dynamiczny_min_soc": diag.get("dynamic_min_soc_pct"),
            "status_emhass": "Optymalny" if diag.get("emhass", {}).get("last_mpc_success") else "Brak danych / Błąd",
            "ostatnie_przeliczenie_mpc": diag.get("emhass", {}).get("last_mpc_success"),
            "entities_health": diag.get("entities_health", {}),
            "recent_logs": diag.get("recent_logs", []),
            "emhass_summary": diag.get("emhass", {}).get("last_payload_summary", {}),
            "guards": diag.get("guards", {}),
            "live_sensors": diag.get("live_sensors", {}),
            "eeprom_writes": diag.get("eeprom_writes", {}),
        }


class SmartStorageEepromWritesSensor(CoordinatorEntity[SmartStorageCoordinator], RestoreEntity, SensorEntity):
    """Diagnostic sensor tracking actual physical EEPROM/register writes to the inverter (persistent across HA restarts)."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_inverter_writes"
        self._attr_has_entity_name = True
        self._attr_translation_key = "inverter_writes"
        self._attr_icon = "mdi:chip"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._entry_id: str = entry.entry_id
        self._restored_initial_count: int = 0
        self._store: Any = None

    @property
    def native_unit_of_measurement(self) -> str:
        """Return localized unit for inverter write count."""
        lang = getattr(getattr(self.hass, "config", None), "language", None) if self.hass else None
        return "zapisów" if (lang and lang.lower().startswith("pl")) else "writes"

    async def async_added_to_hass(self) -> None:
        """Restore persistent EEPROM stats from HA Store (with RestoreEntity fallback) and bind auto-save."""
        await super().async_added_to_hass()
        from homeassistant.helpers.storage import Store
        from .const import DOMAIN

        self._store = Store(self.hass, 1, f"{DOMAIN}_eeprom_stats_{self._entry_id}")
        inverter = getattr(self.coordinator, "inverter", None)
        stored = await self._store.async_load()

        if isinstance(stored, dict) and stored:
            try:
                self._restored_initial_count = max(0, int(float(stored.get("total_count", 0))))
            except (ValueError, TypeError):
                self._restored_initial_count = 0
            if inverter and hasattr(inverter, "restore_write_stats"):
                inverter.restore_write_stats(self._restored_initial_count, stored)
        else:
            last_state = await self.async_get_last_state()
            restored_val = 0
            last_attrs: dict[str, Any] = {}
            if last_state and last_state.state not in (None, "unknown", "unavailable"):
                try:
                    restored_val = max(0, int(float(last_state.state)))
                except (ValueError, TypeError):
                    restored_val = 0
                if isinstance(last_state.attributes, dict):
                    last_attrs = dict(last_state.attributes)
            self._restored_initial_count = restored_val
            if inverter and hasattr(inverter, "restore_write_stats"):
                inverter.restore_write_stats(restored_val, last_attrs)
                await self._store.async_save(inverter.export_write_stats())
            elif inverter and restored_val > 0 and getattr(inverter, "total_write_offset", 0) == 0:
                inverter.total_write_offset = restored_val

        if inverter and hasattr(inverter, "export_write_stats"):
            inverter._on_write_callback = lambda: self._store.async_delay_save(
                inverter.export_write_stats, 5.0
            )

    @property
    def native_value(self) -> int:
        """Return cumulative lifetime write count (restored offset + session writes)."""
        inverter = getattr(self.coordinator, "inverter", None)
        if inverter:
            return getattr(inverter, "total_write_count", self.coordinator.inverter_write_count)
        return self._restored_initial_count + self.coordinator.inverter_write_count

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose detailed persistent breakdown of inverter writes."""
        inverter = getattr(self.coordinator, "inverter", None)
        if inverter and hasattr(inverter, "get_write_stats"):
            stats = inverter.get_write_stats()
            return {
                **stats,
                "zapisy_w_biezacej_sesji": stats["session_count"],
                "poprzedni_stan_przed_restartem": self._restored_initial_count,
                "ostatni_zapis_encja": stats["last_write_entity"],
                "ostatnia_wartosc": stats["last_write_value"],
                "czas_ostatniego_zapisu": stats["last_write_time"],
                "zapisy_wedlug_encji": stats["writes_by_entity"],
                "historia_zapisow": stats["recent_writes"],
            }
        session_writes = getattr(inverter, "session_write_count", self.coordinator.inverter_write_count)
        return {
            "zapisy_w_biezacej_sesji": session_writes,
            "poprzedni_stan_przed_restartem": self._restored_initial_count,
            "ostatni_zapis_encja": getattr(inverter, "last_write_entity", None),
            "ostatnia_wartosc": getattr(inverter, "last_write_value", None),
            "czas_ostatniego_zapisu": getattr(inverter, "last_write_time", None),
            "zapisy_wedlug_encji": getattr(inverter, "writes_by_entity", {}),
            "historia_zapisow": getattr(inverter, "writes_log", []),
        }


class SmartStorageLoadObserverP85Sensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Passive observer sensor tracking P85 percentile load profile from recorder history."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_load_observer_p85"
        self._attr_has_entity_name = True
        self._attr_translation_key = "load_observer_p85"
        self._attr_icon = "mdi:chart-bell-curve"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_device_class = SensorDeviceClass.POWER
        self._attr_native_unit_of_measurement = "W"

    @property
    def native_value(self) -> float | None:
        """Return the mean daily P85 power in Watts for the active day type (workday vs freeday)."""
        data = getattr(self.coordinator, "_load_observer_data", {})
        val = data.get("mean_daily_p85_w")
        return round(float(val), 1) if val is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose active profile curves as well as dedicated workdays and freedays profiles."""
        data = getattr(self.coordinator, "_load_observer_data", {})
        workdays = data.get("workdays", {})
        freedays = data.get("freedays", {})
        return {
            "mode": data.get("mode", "OBSERVER_PASSIVE"),
            "typ_dnia": "wolny / weekend" if data.get("is_today_free_day") else "roboczy",
            "sample_days": data.get("sample_days", 0),
            "sample_workdays": data.get("sample_workdays", 0),
            "sample_freedays": data.get("sample_freedays", 0),
            "forecasts": data.get("forecasts_p85", []),
            "p50_median": data.get("forecasts_p50", []),
            "mean_profile": data.get("forecasts_mean", []),
            "profile_workdays_p85": workdays.get("forecasts_p85", []),
            "profile_freedays_p85": freedays.get("forecasts_p85", []),
            "profile_workdays_mean": workdays.get("forecasts_mean", []),
            "profile_freedays_mean": freedays.get("forecasts_mean", []),
            "last_calculated": data.get("last_calculated"),
        }






class SmartStorageScheduleArchetypeSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Exposes the active schedule / shift work archetype for Home Assistant automations."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["biuro", "home_office", "weekend_wolne", "nocka"]

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_active_schedule_archetype"
        self._attr_has_entity_name = True
        self._attr_translation_key = "active_schedule_archetype"
        self._attr_icon = "mdi:calendar-account"

    @property
    def native_value(self) -> str:
        """Return the active archetype for today: biuro, home_office, weekend_wolne, or nocka."""
        res = getattr(self.coordinator, "_schedule_today", None)
        return getattr(res, "archetype", "biuro") if res else "biuro"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return details of evaluation including tomorrow's archetype and calendar summary."""
        res_today = getattr(self.coordinator, "_schedule_today", None)
        res_tomorrow = getattr(self.coordinator, "_schedule_tomorrow", None)

        return {
            "archetype_tomorrow": getattr(res_tomorrow, "archetype", "biuro") if res_tomorrow else "biuro",
            "source_event_title": getattr(res_today, "source_event_title", None) if res_today else None,
            "source_entity": getattr(res_today, "source_entity", None) if res_today else None,
            "work_mode_detected": getattr(res_today, "work_mode_detected", "standard") if res_today else "standard",
            "confidence": getattr(res_today, "confidence", "standard") if res_today else "standard",
            "is_home_occupied_today": getattr(res_today, "is_home_occupied", False) if res_today else False,
            "is_home_occupied_tomorrow": getattr(res_tomorrow, "is_home_occupied", False) if res_tomorrow else False,
        }


class _EnergyLedgerBaseSensor(CoordinatorEntity[SmartStorageCoordinator], SensorEntity):
    """Base helper for factual Energy Ledger entities."""

    _ledger_key: str = ""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_has_entity_name = True

    def _value(self) -> Any:
        snap = self.coordinator.get_energy_snapshot()
        return snap.get(self._ledger_key)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        snap = self.coordinator.get_energy_snapshot()
        return {
            "hourly_netting": snap.get("hourly_netting"),
            "coverage_ratio": snap.get("coverage_ratio"),
            "low_confidence": snap.get("low_confidence"),
            "valid_intervals": snap.get("valid_intervals"),
            "missing_intervals": snap.get("missing_intervals"),
            "quality_status": snap.get("quality_status"),
            "started_at": snap.get("started_at"),
            "month_started_at": snap.get("month_started_at"),
        }


class SmartStorageEnergyNetCostTodaySensor(_EnergyLedgerBaseSensor):
    """Factual net energy cost today (hourly-netted import minus export)."""

    _ledger_key = "net_cost_today"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_net_cost_today"
        self._attr_translation_key = "energy_ledger_net_cost_today"
        self._attr_native_unit_of_measurement = str(getattr(coordinator.hass.config, "currency", "PLN"))
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_class = SensorDeviceClass.MONETARY

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 2)


class SmartStorageEnergyNetCostMonthSensor(_EnergyLedgerBaseSensor):
    """Factual net energy cost this month (hourly-netted import minus export)."""

    _ledger_key = "net_cost_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_net_cost_month"
        self._attr_translation_key = "energy_ledger_net_cost_month"
        self._attr_native_unit_of_measurement = str(getattr(coordinator.hass.config, "currency", "PLN"))
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_class = SensorDeviceClass.MONETARY

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 2)


class SmartStorageEnergyImportCostMonthSensor(_EnergyLedgerBaseSensor):
    """Factual grid import cost this month."""

    _ledger_key = "import_cost_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_import_cost_month"
        self._attr_translation_key = "energy_ledger_import_cost_month"
        self._attr_native_unit_of_measurement = str(getattr(coordinator.hass.config, "currency", "PLN"))
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_class = SensorDeviceClass.MONETARY

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 2)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        snap = self.coordinator.get_energy_snapshot()
        attrs["import_kwh_month"] = snap.get("import_kwh_month", 0.0)
        attrs["cheap_import_kwh_month"] = snap.get("cheap_import_kwh_month", 0.0)
        attrs["peak_import_kwh_month"] = snap.get("peak_import_kwh_month", 0.0)
        return attrs


class SmartStorageEnergyExportRevenueMonthSensor(_EnergyLedgerBaseSensor):
    """Factual grid export revenue / deposit this month."""

    _ledger_key = "export_revenue_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_export_revenue_month"
        self._attr_translation_key = "energy_ledger_export_revenue_month"
        self._attr_native_unit_of_measurement = str(getattr(coordinator.hass.config, "currency", "PLN"))
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_class = SensorDeviceClass.MONETARY

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 2)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        snap = self.coordinator.get_energy_snapshot()
        attrs["export_kwh_month"] = snap.get("export_kwh_month", 0.0)
        attrs["avg_sell_price_month"] = snap.get("avg_sell_price_month", 0.0)
        return attrs


class SmartStorageEnergyAvgBuyPriceMonthSensor(_EnergyLedgerBaseSensor):
    """Weighted average grid buy price this month."""

    _ledger_key = "avg_buy_price_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        cur = str(getattr(coordinator.hass.config, "currency", "PLN"))
        self._attr_unique_id = f"{entry.entry_id}_energy_avg_buy_price_month"
        self._attr_translation_key = "energy_ledger_avg_buy_price_month"
        self._attr_native_unit_of_measurement = f"{cur}/kWh"
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        snap = self.coordinator.get_energy_snapshot()
        attrs["tariff_avg_buy_price_month"] = snap.get("tariff_avg_buy_price_month", 0.0)
        return attrs


class SmartStorageEnergyCheapImportShareMonthSensor(_EnergyLedgerBaseSensor):
    """Percentage of grid import occurring during cheap tariff hours."""

    _ledger_key = "cheap_import_share_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_cheap_import_share_month"
        self._attr_translation_key = "energy_ledger_cheap_import_share_month"
        self._attr_native_unit_of_measurement = "%"
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 1)


class SmartStorageEnergyBatteryCyclesMonthSensor(_EnergyLedgerBaseSensor):
    """Equivalent full battery cycles (EFC) this month."""

    _ledger_key = "battery_cycles_month"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_battery_cycles_month"
        self._attr_translation_key = "energy_ledger_battery_cycles_month"
        self._attr_native_unit_of_measurement = "EFC"
        self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0), 2)


class SmartStorageEnergyCoverageSensor(_EnergyLedgerBaseSensor):
    """Energy ledger data coverage ratio."""

    _ledger_key = "coverage_ratio"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_coverage"
        self._attr_translation_key = "energy_ledger_data_coverage"
        self._attr_native_unit_of_measurement = "%"
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> float:
        return round(float(self._value() or 0.0) * 100.0, 1)


class SmartStorageEnergyModeSensor(_EnergyLedgerBaseSensor):
    """Energy ledger operation mode."""

    _ledger_key = "mode"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_mode"
        self._attr_translation_key = "energy_ledger_mode"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> str:
        return str(self._value() or "active")


class SmartStorageEnergyQualitySensor(_EnergyLedgerBaseSensor):
    """Energy ledger last quality status."""

    _ledger_key = "quality_status"

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_energy_quality"
        self._attr_translation_key = "energy_ledger_quality"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> str:
        return str(self._value() or "waiting_data")

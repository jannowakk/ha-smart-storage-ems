"""Binary sensors for Smart Storage EMS."""

from typing import Any
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import (
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    DOMAIN,
)
from .coordinator import SmartStorageCoordinator
from .device import build_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Smart Storage EMS binary sensors."""
    coordinator: SmartStorageCoordinator = hass.data[DOMAIN][entry.entry_id]

    binary_sensors: list[BinarySensorEntity] = [
        SmartStorageHomeOccupiedBinarySensor(coordinator, entry),
        SmartStorageCheapTariffBinarySensor(coordinator, entry),
        SmartStoragePvSurplusBinarySensor(coordinator, entry),
    ]

    async_add_entities(binary_sensors)


class SmartStorageHomeOccupiedBinarySensor(CoordinatorEntity[SmartStorageCoordinator], BinarySensorEntity):
    """Binary sensor indicating daytime house occupancy based on schedule archetype (e.g. for HVAC / DHW)."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_home_occupied_today"
        self._attr_has_entity_name = True
        self._attr_translation_key = "home_occupied_today"
        self._attr_icon = "mdi:home-account"
        self._attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    @property
    def is_on(self) -> bool:
        """Return True if today's archetype indicates daytime occupancy (home_office or weekend_wolne)."""
        res = getattr(self.coordinator, "_schedule_today", None)
        return bool(getattr(res, "is_home_occupied", False)) if res else False

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra details about today and tomorrow occupancy."""
        res_today = getattr(self.coordinator, "_schedule_today", None)
        res_tomorrow = getattr(self.coordinator, "_schedule_tomorrow", None)

        return {
            "archetype_today": getattr(res_today, "archetype", "biuro") if res_today else "biuro",
            "archetype_tomorrow": getattr(res_tomorrow, "archetype", "biuro") if res_tomorrow else "biuro",
            "occupied_tomorrow": getattr(res_tomorrow, "is_home_occupied", False) if res_tomorrow else False,
            "source_event_title": getattr(res_today, "source_event_title", None) if res_today else None,
        }


class SmartStorageCheapTariffBinarySensor(CoordinatorEntity[SmartStorageCoordinator], BinarySensorEntity):
    """Binary sensor indicating an active cheap tariff zone (e.g. for EV charging, boilers, appliances)."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_cheap_tariff_active"
        self._attr_has_entity_name = True
        self._attr_translation_key = "cheap_tariff_active"
        self._attr_icon = "mdi:cash-check"

    @property
    def is_on(self) -> bool:
        """Return True if current time slot is in a cheap buy-price zone."""
        return bool(self.coordinator._is_cheap_buy_price(dt_util.now()))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose active tariff metadata for user automations."""
        buy_prices = getattr(self.coordinator, "_buy_prices", [])
        sell_prices = getattr(self.coordinator, "_sell_prices", [])
        return {
            "tariff_mode": getattr(self.coordinator, "_tariff_mode", None),
            "current_buy_price": buy_prices[0] if buy_prices else None,
            "current_sell_price": sell_prices[0] if sell_prices else None,
        }


class SmartStoragePvSurplusBinarySensor(CoordinatorEntity[SmartStorageCoordinator], BinarySensorEntity):
    """Binary sensor indicating available PV surplus above house load when battery is full or low-RCE export is planned."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_pv_surplus_available"
        self._attr_has_entity_name = True
        self._attr_translation_key = "pv_surplus_available"
        self._attr_icon = "mdi:solar-power-variant"

    def _compute_metrics(self) -> tuple[float, float, float, float, float, float]:
        pv_w = self.coordinator._get_float_state(self.coordinator.config.get(CONF_SENSOR_PV_POWER), 0.0)
        load_w = self.coordinator._get_float_state(self.coordinator.config.get(CONF_SENSOR_LOAD_POWER), 0.0)
        soc_pct = self.coordinator._get_float_state(self.coordinator.config.get(CONF_SENSOR_SOC), 0.0)
        p_grid = self.coordinator._get_float_state("sensor.p_grid_forecast", 0.0)
        buy_prices = getattr(self.coordinator, "_buy_prices", [])
        sell_prices = getattr(self.coordinator, "_sell_prices", [])
        buy_now = float(buy_prices[0]) if buy_prices else 0.90
        sell_now = float(sell_prices[0]) if sell_prices else 0.40
        return pv_w, load_w, soc_pct, p_grid, buy_now, sell_now

    @property
    def is_on(self) -> bool:
        """Return True when real PV surplus >= 500W and battery is near full (>=95%) or cheap-RCE export is planned."""
        pv_w, load_w, soc_pct, p_grid, buy_now, sell_now = self._compute_metrics()
        surplus_w = pv_w - load_w
        if surplus_w < 500.0:
            return False
        if soc_pct >= 95.0:
            return True
        return p_grid < -500.0 and sell_now <= buy_now

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose available surplus watts for EV / Power-to-Heat automations."""
        pv_w, load_w, soc_pct, _, _, sell_now = self._compute_metrics()
        return {
            "dostepna_nadwyzka_w": round(max(0.0, pv_w - load_w), 0),
            "pv_power_w": round(pv_w, 0),
            "load_power_w": round(load_w, 0),
            "battery_soc_pct": round(soc_pct, 1),
            "current_sell_price": round(sell_now, 4),
        }

"""Switch entities for Smart Storage EMS."""

from typing import Any
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_ENABLE_IMPORT_GUARD, CONF_HOME_OFFICE_MODE, CONF_OBSERVER_ONLY_MODE, DOMAIN
from .coordinator import SmartStorageCoordinator
from .device import build_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Smart Storage EMS switch entities."""
    coordinator: SmartStorageCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SmartStorageImportGuardSwitch(coordinator, entry),
            SmartStorageStormReserveSwitch(coordinator, entry),
            SmartStorageObserverOnlySwitch(coordinator, entry),
            SmartStorageHomeOfficeSwitch(coordinator, entry),
        ]
    )


class SmartStorageImportGuardSwitch(CoordinatorEntity[SmartStorageCoordinator], SwitchEntity, RestoreEntity):
    """Switch to toggle real-time Strażnik Importu."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_import_guard"
        self._attr_has_entity_name = True
        self._attr_translation_key = "import_guard"
        self._attr_icon = "mdi:shield-check"

    async def async_added_to_hass(self) -> None:
        """Restore state on startup unless explicitly configured via Options Flow."""
        await super().async_added_to_hass()
        if (
            CONF_ENABLE_IMPORT_GUARD in self._entry.options
            and self._entry.options[CONF_ENABLE_IMPORT_GUARD] is not None
        ):
            # Options checkbox is authoritative; prevent RestoreEntity from reverting user's change on reload
            self.coordinator.import_guard.set_enabled(bool(self._entry.options[CONF_ENABLE_IMPORT_GUARD]))
            return
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in ("on", "off"):
            self.coordinator.import_guard.set_enabled(last_state.state == "on")

    @property
    def is_on(self) -> bool:
        """Return true if guard is enabled."""
        return self.coordinator.import_guard.enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the guard."""
        self.coordinator.import_guard.set_enabled(True)
        self.coordinator._notify_coordinator_update()
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the guard."""
        self.coordinator.import_guard.set_enabled(False)
        self.coordinator._notify_coordinator_update()
        self.async_write_ha_state()


class SmartStorageStormReserveSwitch(CoordinatorEntity[SmartStorageCoordinator], SwitchEntity, RestoreEntity):
    """Switch to toggle weather storm alert battery reserve."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_storm_reserve"
        self._attr_has_entity_name = True
        self._attr_translation_key = "storm_reserve"
        self._attr_icon = "mdi:weather-lightning"

    async def async_added_to_hass(self) -> None:
        """Restore state on startup."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None:
            self.coordinator.storm_reserve_enabled = (last_state.state == "on")
            self.coordinator.calculate_dynamic_min_soc()

    @property
    def is_on(self) -> bool:
        """Return true if storm reserve is enabled."""
        return self.coordinator.storm_reserve_enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on storm reserve."""
        self.coordinator.storm_reserve_enabled = True
        self.coordinator.calculate_dynamic_min_soc()
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off storm reserve."""
        self.coordinator.storm_reserve_enabled = False
        self.coordinator.calculate_dynamic_min_soc()
        self.async_write_ha_state()


class SmartStorageObserverOnlySwitch(CoordinatorEntity[SmartStorageCoordinator], SwitchEntity, RestoreEntity):
    """Switch to toggle Observer Only (Dry-Run / Simulation) mode."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_observer_only_mode"
        self._attr_has_entity_name = True
        self._attr_translation_key = "observer_only_mode"
        self._attr_icon = "mdi:eye-outline"

    async def async_added_to_hass(self) -> None:
        """Restore state on startup, respecting explicit Options Flow override."""
        await super().async_added_to_hass()
        if (
            CONF_OBSERVER_ONLY_MODE in self._entry.options
            and self._entry.options[CONF_OBSERVER_ONLY_MODE] is not None
        ):
            self.coordinator.set_observer_only_mode(bool(self._entry.options[CONF_OBSERVER_ONLY_MODE]))
            return
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in ("on", "off"):
            self.coordinator.set_observer_only_mode(last_state.state == "on")

    @property
    def is_on(self) -> bool:
        """Return true if observer-only mode is active."""
        return self.coordinator.observer_only_mode

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on observer mode (blocks physical writes)."""
        self.coordinator.set_observer_only_mode(True)
        await self.coordinator.async_enforce_plan()
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off observer mode (resumes normal actuation)."""
        self.coordinator.set_observer_only_mode(False)
        await self.coordinator.async_enforce_plan()
        self.async_write_ha_state()


class SmartStorageHomeOfficeSwitch(CoordinatorEntity[SmartStorageCoordinator], SwitchEntity, RestoreEntity):
    """Switch to toggle Home Office (Praca Zdalna) mode as default workday profile."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_home_office_mode"
        self._attr_has_entity_name = True
        self._attr_translation_key = "home_office_mode"
        self._attr_icon = "mdi:laptop-account"

    async def async_added_to_hass(self) -> None:
        """Restore state on startup."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None:
            is_on = (last_state.state == "on")
            await self.coordinator.async_set_home_office_mode(is_on)

    @property
    def is_on(self) -> bool:
        """Return true if home office mode is active."""
        return getattr(self.coordinator, "home_office_mode_enabled", True)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on home office mode."""
        await self.coordinator.async_set_home_office_mode(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off home office mode."""
        await self.coordinator.async_set_home_office_mode(False)
        self.async_write_ha_state()



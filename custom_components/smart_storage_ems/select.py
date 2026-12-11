"""Select entity for Smart Storage EMS operation mode."""

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, OPERATION_MODES, OPERATION_MODE_AUTO
from .coordinator import SmartStorageCoordinator
from .device import build_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Smart Storage EMS select entities."""
    coordinator: SmartStorageCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SmartStorageModeSelect(coordinator, entry)])


class SmartStorageModeSelect(CoordinatorEntity[SmartStorageCoordinator], SelectEntity, RestoreEntity):
    """Select entity for choosing EMS operation mode."""

    def __init__(self, coordinator: SmartStorageCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_device_info(entry)
        self._attr_unique_id = f"{entry.entry_id}_operation_mode"
        self._attr_has_entity_name = True
        self._attr_translation_key = "operation_mode"
        self._attr_icon = "mdi:tune-vertical"
        self._attr_options = OPERATION_MODES

    async def async_added_to_hass(self) -> None:
        """Restore previously selected operation mode across HA restarts and reloads."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in OPERATION_MODES:
            self.coordinator.operation_mode = last_state.state

    @property
    def current_option(self) -> str:
        """Return the current selected mode."""
        return self.coordinator.operation_mode

    async def async_select_option(self, option: str) -> None:
        """Change the active EMS operation mode."""
        if option in OPERATION_MODES:
            prev_mode = self.coordinator.operation_mode
            self.coordinator.operation_mode = option
            if option == OPERATION_MODE_AUTO and prev_mode != OPERATION_MODE_AUTO:
                self.coordinator.track_task(
                    self.hass.async_create_task(self.coordinator.async_run_mpc())
                )
            else:
                await self.coordinator.async_enforce_plan()
            self.async_write_ha_state()

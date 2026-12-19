"""Smart Storage EMS Home Assistant Integration."""

import logging
import os
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import SmartStorageCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.BUTTON,
]


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Register custom Lovelace cards in Home Assistant frontend (once)."""
    flag_key = f"{DOMAIN}_frontend_registered"
    if hass.data.get(flag_key):
        return

    frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
    manifest_version = "1.5.1"
    try:
        import json
        manifest_path = os.path.join(os.path.dirname(__file__), "manifest.json")
        with open(manifest_path, encoding="utf-8") as mf:
            manifest_version = str(json.load(mf).get("version", manifest_version))
    except Exception:
        pass

    cards = [
        ("smart-storage-card.js", "/smart_storage_ems/smart-storage-card.js"),
        ("smart-storage-chart-card.js", "/smart_storage_ems/smart-storage-chart-card.js"),
        ("smart-storage-diagnostic-card.js", "/smart_storage_ems/smart-storage-diagnostic-card.js"),
        ("smart-storage-ledger-card.js", "/smart_storage_ems/smart-storage-ledger-card.js"),
    ]

    for filename, url_path in cards:
        card_path = os.path.join(frontend_dir, filename)
        if not os.path.exists(card_path):
            continue

        try:
            from homeassistant.components.http import StaticPathConfig
            await hass.http.async_register_static_paths([StaticPathConfig(url_path, card_path, False)])
        except RuntimeError:
            pass
        except (ImportError, AttributeError):
            if hasattr(hass.http, "register_static_path"):
                try:
                    hass.http.register_static_path(url_path, card_path, False)
                except Exception:
                    pass

        try:
            from homeassistant.components.frontend import add_extra_js_url
            add_extra_js_url(hass, f"{url_path}?v={manifest_version}")
        except Exception as err:
            _LOGGER.debug("Could not add extra js url for %s: %s", filename, err)

    hass.data[flag_key] = True


_LEGACY_POLISH_ENTITY_NAMES: frozenset[str] = frozenset(
    {
        "Status",
        "Moc Zadana",
        "Dynamiczny Min SoC",
        "Tryb Sezonowy",
        "Zalecana Akcja",
        "SolarSonar 48h (Prognoza PV)",
        "Prognoza PV (48h)",
        "Prognoza Zużycia Domu (48h)",
        "Diagnostyka",
        "Licznik Zapisów Falownika",
        "Obserwator Zużycia P85",
        "Aktywny Archetyp Grafiku",
        "Strażnik Importu",
        "Rezerwa Burzowa",
        "Tryb Obserwatora (Tylko Symulacja)",
        "Praca Zdalna (Home Office)",
        "Przelicz MPC Teraz",
        "Tryb Pracy",
        "Domownik Obecny w Ciągu Dnia",
        "Tania Strefa Taryfowa",
        "Nadwyżka PV (Dom i Magazyn Zabezpieczone)",
    }
)


async def _async_migrate_entities_to_device(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Bind pre-existing registry entities (device_id=None) to the shared service device
    and clear legacy hardcoded Polish names so HA translation_key takes effect."""
    try:
        from homeassistant.helpers import device_registry as dr
        from homeassistant.helpers import entity_registry as er

        from .device import build_device_info

        dev_reg = dr.async_get(hass)
        device = dev_reg.async_get_or_create(
            config_entry_id=entry.entry_id, **build_device_info(entry)
        )
        ent_reg = er.async_get(hass)
        for ent_entry in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
            update_kwargs: dict[str, Any] = {}
            if ent_entry.device_id != device.id:
                update_kwargs["device_id"] = device.id
            if getattr(ent_entry, "name", None) in _LEGACY_POLISH_ENTITY_NAMES:
                update_kwargs["name"] = None
            if update_kwargs:
                ent_reg.async_update_entity(ent_entry.entity_id, **update_kwargs)
    except Exception as err:  # noqa: BLE001 - never break setup because of migration
        _LOGGER.warning("Could not migrate entities to service device: %s", err)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Smart Storage EMS from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    await _async_register_frontend(hass)

    coordinator = SmartStorageCoordinator(
        hass, {**entry.data, **entry.options}, entry_id=entry.entry_id
    )
    await coordinator.async_setup()

    # Initial data load & schedule periodic 30-min refresh
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await _async_migrate_entities_to_device(hass, entry)

    # Enforce plan AFTER RestoreEntity platforms (select/switch) restore manual modes & reserves
    await coordinator.async_enforce_plan()

    entry.async_on_unload(entry.add_update_listener(async_update_options))
    return True


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload integration when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinator: SmartStorageCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        for unsub in coordinator._unsubscribe_listeners:
            unsub()
        await coordinator.async_cancel_tasks()
        await coordinator.async_shutdown()
    return unload_ok

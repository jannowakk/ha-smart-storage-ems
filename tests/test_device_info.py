"""Unit tests verifying shared DeviceInfo and unchanged entity naming across all platforms."""

from __future__ import annotations

import asyncio
import json
import os
from unittest.mock import MagicMock

from custom_components.smart_storage_ems.const import DOMAIN
from custom_components.smart_storage_ems.device import build_device_info
from custom_components.smart_storage_ems import (
    binary_sensor,
    button,
    select,
    sensor,
    switch,
)


def _make_mock_hass_and_entry():
    entry = MagicMock()
    entry.entry_id = "test_entry_123"
    entry.data = {}
    entry.options = {}

    coordinator = MagicMock()
    coordinator.config = {}
    coordinator.options = {}
    coordinator.sensor_prefix = ""
    coordinator._load_observer_data = {}
    coordinator.is_observer_only = False
    coordinator.observer_only_mode = False

    hass = MagicMock()
    hass.data = {DOMAIN: {entry.entry_id: coordinator}}
    return hass, entry, coordinator


def test_build_device_info_fields():
    """Verify build_device_info populates all required metadata and manifest version."""
    entry = MagicMock()
    entry.entry_id = "abc_entry"
    info = build_device_info(entry)

    manifest_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "custom_components",
        "smart_storage_ems",
        "manifest.json",
    )
    with open(manifest_path, encoding="utf-8") as fh:
        expected_version = json.load(fh)["version"]

    assert info["identifiers"] == {(DOMAIN, "abc_entry")}
    assert info["name"] == "Smart Storage EMS"
    assert info["manufacturer"] == "Smart Storage EMS"
    assert info["model"] == "Energy Management System"
    assert info["sw_version"] == expected_version
    assert info["configuration_url"] == "https://github.com/jannowakk/ha-smart-storage-ems"
    assert str(info["entry_type"]).lower().endswith("service")


def test_all_platforms_attach_device_info_without_has_entity_name():
    """Verify every entity across all 5 platforms gets DeviceInfo and valid en/pl translations."""
    import json
    from pathlib import Path

    trans_dir = Path(__file__).resolve().parent.parent / "custom_components" / "smart_storage_ems" / "translations"
    en_entities = json.loads((trans_dir / "en.json").read_text(encoding="utf-8")).get("entity", {})
    pl_entities = json.loads((trans_dir / "pl.json").read_text(encoding="utf-8")).get("entity", {})

    hass, entry, _ = _make_mock_hass_and_entry()
    platforms = [
        ("sensor", sensor),
        ("binary_sensor", binary_sensor),
        ("select", select),
        ("switch", switch),
        ("button", button),
    ]

    total_entities = 0
    seen_unique_ids: set[str] = set()
    for pname, mod in platforms:
        created = []
        asyncio.run(mod.async_setup_entry(hass, entry, created.extend))
        assert created, f"No entities created for platform {pname}"
        for ent in created:
            total_entities += 1
            dev_info = getattr(ent, "_attr_device_info", None)
            assert dev_info is not None, f"{ent.__class__.__name__} missing _attr_device_info"
            assert dev_info["identifiers"] == {(DOMAIN, entry.entry_id)}, (
                f"{ent.__class__.__name__} has wrong identifiers: {dev_info}"
            )
            assert getattr(ent, "_attr_has_entity_name", False) is True, (
                f"{ent.__class__.__name__} must set _attr_has_entity_name=True for HA translations"
            )
            assert getattr(ent, "_attr_name", None) is None, (
                f"{ent.__class__.__name__} must NOT hardcode _attr_name (use translation_key)"
            )
            tkey = getattr(ent, "_attr_translation_key", None)
            assert tkey, f"{ent.__class__.__name__} missing _attr_translation_key"
            assert en_entities.get(pname, {}).get(tkey, {}).get("name"), (
                f"Missing English translation for {pname}.{tkey}"
            )
            assert pl_entities.get(pname, {}).get(tkey, {}).get("name"), (
                f"Missing Polish translation for {pname}.{tkey}"
            )
            uid = getattr(ent, "_attr_unique_id", None)
            assert uid, f"{ent.__class__.__name__} missing _attr_unique_id"
            assert uid not in seen_unique_ids, f"Duplicate unique_id: {uid}"
            seen_unique_ids.add(uid)

    assert total_entities >= 19, f"Expected >=19 entities across 5 platforms, got {total_entities}"


def test_migrate_entities_binds_orphans_to_service_device():
    """Entities with device_id=None get bound to the service device; others untouched."""
    import sys
    import types

    from custom_components.smart_storage_ems import _async_migrate_entities_to_device

    hass, entry, _ = _make_mock_hass_and_entry()
    device = types.SimpleNamespace(id="dev_1")
    created_kwargs = {}

    class FakeDevReg:
        def async_get_or_create(self, **kwargs):
            created_kwargs.update(kwargs)
            return device

    updates = []

    class FakeEntReg:
        def async_update_entity(self, entity_id, **kwargs):
            updates.append((entity_id, kwargs))

    ents = [
        types.SimpleNamespace(entity_id="sensor.a", device_id=None),
        types.SimpleNamespace(entity_id="sensor.b", device_id="other"),
        types.SimpleNamespace(entity_id="sensor.c", device_id="dev_1"),
    ]
    fake_dr = types.SimpleNamespace(async_get=lambda _h: FakeDevReg())
    fake_er = types.SimpleNamespace(
        async_get=lambda _h: FakeEntReg(),
        async_entries_for_config_entry=lambda _r, _eid: ents,
    )
    helpers = sys.modules["homeassistant.helpers"]
    old = (getattr(helpers, "device_registry", None), getattr(helpers, "entity_registry", None))
    helpers.device_registry, helpers.entity_registry = fake_dr, fake_er
    try:
        asyncio.run(_async_migrate_entities_to_device(hass, entry))
    finally:
        helpers.device_registry, helpers.entity_registry = old

    assert created_kwargs["config_entry_id"] == entry.entry_id
    assert created_kwargs["identifiers"] == {(DOMAIN, entry.entry_id)}
    assert updates == [
        ("sensor.a", {"device_id": "dev_1"}),
        ("sensor.b", {"device_id": "dev_1"}),
    ]

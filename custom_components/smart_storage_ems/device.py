"""Shared Home Assistant DeviceInfo for all Smart Storage EMS entities."""

from __future__ import annotations

import json
import os
from typing import Any

try:
    from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
except Exception:  # noqa: BLE001 - pure-python test environments / stubs
    DeviceEntryType = None  # type: ignore[assignment]
    DeviceInfo = None  # type: ignore[assignment]

from .const import DOMAIN


def _read_manifest_version() -> str | None:
    try:
        path = os.path.join(os.path.dirname(__file__), "manifest.json")
        with open(path, encoding="utf-8") as fh:
            return str(json.load(fh).get("version") or "") or None
    except Exception:  # noqa: BLE001
        return None


# Read once at import time (executor thread) so build_device_info() does no disk I/O on the event loop.
_MANIFEST_VERSION: str | None = _read_manifest_version()


def build_device_info(entry: Any) -> Any:
    """Return DeviceInfo (service-type device) shared by all entities of a config entry.

    Falls back to a plain dict (identical shape at runtime) when HA classes are unavailable/stubbed.
    """
    entry_id = getattr(entry, "entry_id", None) or "smart_storage_ems"
    raw_title = getattr(entry, "title", None)
    name = raw_title.strip() if isinstance(raw_title, str) and raw_title.strip() else "Smart Storage EMS"
    service = getattr(DeviceEntryType, "SERVICE", None) if DeviceEntryType is not None else None
    kwargs: dict[str, Any] = {
        "identifiers": {(DOMAIN, entry_id)},
        "name": name,
        "manufacturer": "Smart Storage EMS",
        "model": "Energy Management System",
        "sw_version": _MANIFEST_VERSION,
        "entry_type": service if isinstance(service, str) else "service",
        "configuration_url": "https://github.com/jannowakk/ha-smart-storage-ems",
    }
    if callable(DeviceInfo):
        res = DeviceInfo(**kwargs)
        return res if isinstance(res, dict) else kwargs
    return kwargs

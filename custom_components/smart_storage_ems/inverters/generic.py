"""Generic / Custom YAML (Sensors-Only) Inverter Driver for Smart Storage EMS.

This driver never writes to physical inverter registers. Instead, the EMS engine
runs its full optimization, tariff, reserve, and guard logic and exposes stable,
language-independent action sensors (`sensor.smart_storage_ems_zalecana_akcja`,
`sensor.smart_storage_ems_moc_zadana`) so users with any inverter brand
(Huawei, Fronius, SMA, SolarEdge, Victron, Growatt, Tesla, etc.) can wire their
own lightweight YAML automation.
"""

import logging
from typing import Any
from homeassistant.core import HomeAssistant

from .base import BaseInverter

_LOGGER = logging.getLogger(__name__)


class GenericInverter(BaseInverter):
    """No-op hardware driver for custom YAML / external automation control."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        super().__init__(hass, config)
        self._last_mode: str = "self_consumption"

    async def async_hold_battery(self) -> None:
        self._last_mode = "hold_standby"
        _LOGGER.debug("GenericInverter: recommended action -> hold_standby (no hardware write)")

    async def async_self_consumption(self) -> None:
        self._last_mode = "self_consumption"
        _LOGGER.debug("GenericInverter: recommended action -> self_consumption (no hardware write)")

    async def async_charge_battery(self, power_w: int) -> None:
        self._last_mode = "force_charge"
        _LOGGER.debug("GenericInverter: recommended action -> force_charge %dW (no hardware write)", power_w)

    async def async_export_to_grid(self, power_w: int) -> None:
        self._last_mode = "force_discharge"
        _LOGGER.debug("GenericInverter: recommended action -> force_discharge %dW (no hardware write)", power_w)

    async def async_ensure_export_limit(self, min_limit: int = 10000) -> None:
        pass

    def is_in_self_consumption(self) -> bool:
        return self._last_mode == "self_consumption"

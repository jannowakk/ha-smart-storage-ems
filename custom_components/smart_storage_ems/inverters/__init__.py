"""Inverter driver factory."""

from typing import Any
from homeassistant.core import HomeAssistant

from ..const import (
    INVERTER_TYPE_DEYE,
    INVERTER_TYPE_FOXESS,
    INVERTER_TYPE_GENERIC,
    INVERTER_TYPE_GOODWE,
    INVERTER_TYPE_HOYMILES,
    INVERTER_TYPE_SOFAR,
    INVERTER_TYPE_SOLAX,
)
from .base import BaseInverter
from .deye import DeyeInverter
from .foxess import FoxessInverter
from .generic import GenericInverter
from .goodwe import GoodWeInverter
from .hoymiles import HoymilesInverter
from .sofar import SofarInverter
from .solax import SolaxInverter


def get_inverter_driver(hass: HomeAssistant, config: dict[str, Any]) -> BaseInverter:
    """Return the configured inverter driver."""
    inverter_type = config.get("inverter_type", INVERTER_TYPE_GOODWE).lower()
    if inverter_type == INVERTER_TYPE_GOODWE:
        return GoodWeInverter(hass, config)
    if inverter_type == INVERTER_TYPE_DEYE:
        return DeyeInverter(hass, config)
    if inverter_type == INVERTER_TYPE_HOYMILES:
        return HoymilesInverter(hass, config)
    if inverter_type == INVERTER_TYPE_SOFAR:
        return SofarInverter(hass, config)
    if inverter_type == INVERTER_TYPE_FOXESS:
        return FoxessInverter(hass, config)
    if inverter_type == INVERTER_TYPE_SOLAX:
        return SolaxInverter(hass, config)
    if inverter_type == INVERTER_TYPE_GENERIC:
        return GenericInverter(hass, config)
    raise ValueError(f"Unsupported inverter type: {inverter_type}")

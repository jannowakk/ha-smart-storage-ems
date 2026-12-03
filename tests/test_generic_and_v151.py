"""Unit tests for v1.5.1 features: GenericInverter, RecommendedAction, and LoadObserver fixes."""

import asyncio
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
import unittest

from custom_components.smart_storage_ems.const import (
    INVERTER_TYPE_GENERIC,
    ACTION_SELF_CONSUMPTION,
    ACTION_HOLD_STANDBY,
    ACTION_FORCE_CHARGE,
)
from custom_components.smart_storage_ems.inverters import get_inverter_driver
from custom_components.smart_storage_ems.inverters.generic import GenericInverter
from custom_components.smart_storage_ems.load_observer import aggregate_states_to_slots


class TestV151Features(unittest.TestCase):
    """Verify GenericInverter no-op driver and LoadObserver UTC/kW/glitch handling."""

    def test_generic_inverter_factory_and_zero_writes(self):
        driver = get_inverter_driver(None, {"inverter_type": INVERTER_TYPE_GENERIC})
        self.assertIsInstance(driver, GenericInverter)
        self.assertTrue(driver.is_in_self_consumption())

        async def _run():
            await driver.async_hold_battery()
            self.assertFalse(driver.is_in_self_consumption())
            await driver.async_charge_battery(2500)
            await driver.async_export_to_grid(1500)
            await driver.async_ensure_export_limit(10000)
            await driver.async_self_consumption()
            self.assertTrue(driver.is_in_self_consumption())

        asyncio.run(_run())
        self.assertEqual(driver.session_write_count, 0)
        self.assertEqual(driver.total_write_count, 0)

    def test_load_observer_kw_conversion_and_modbus_glitch_filter(self):
        base_ts = datetime(2026, 12, 2, 10, 15, 0)  # naive local slot 20 (10:00-10:30)
        states = [
            SimpleNamespace(state="0.75", attributes={"unit_of_measurement": "kW"}, last_updated=base_ts),
            SimpleNamespace(state="-500", attributes={"unit_of_measurement": "W"}, last_updated=base_ts),
            SimpleNamespace(state="65535", attributes={"unit_of_measurement": "W"}, last_updated=base_ts),
            SimpleNamespace(state="500", attributes={"unit_of_measurement": "W"}, last_updated=base_ts),
        ]
        slots = aggregate_states_to_slots(states)
        self.assertEqual(slots[20], [750.0, 500.0])

    def test_load_observer_utc_to_local_conversion(self):
        # Verify aware UTC timestamp is routed through dt_util.as_local to local slot
        from homeassistant.util import dt as dt_util

        orig_as_local = dt_util.as_local
        try:
            dt_util.as_local = lambda d: d.astimezone(timezone(timedelta(hours=2)))
            utc_ts = datetime(2026, 7, 2, 10, 0, 0, tzinfo=timezone.utc)
            # 10:00 UTC + 2h = 12:00 local -> slot 24
            states = [SimpleNamespace(state="600", attributes={"unit_of_measurement": "W"}, last_updated=utc_ts)]
            slots = aggregate_states_to_slots(states)
            self.assertEqual(slots[24], [600.0])
            self.assertEqual(slots[20], [])
        finally:
            dt_util.as_local = orig_as_local

    def test_goodwe_g20_general_mode_fallback(self):
        from custom_components.smart_storage_ems.inverters.goodwe import GoodWeInverter
        from custom_components.smart_storage_ems.const import CONF_SELECT_EMS_MODE, CONF_SELECT_INVERTER_MODE

        calls = []

        class FakeStates:
            def __init__(self, data):
                self._data = data
            def get(self, eid):
                return self._data.get(eid)

        class FakeServices:
            async def async_call(self, domain, service, service_data, blocking=True):
                calls.append((domain, service, service_data))

        # Case 1: GoodWe GW6K-ETA-G20 (no 'self_use' option, exposes 'general')
        g20_options = ["general", "off_grid", "backup", "eco", "peak_shaving", "eco_charge", "eco_discharge"]
        hass_g20 = SimpleNamespace(
            states=FakeStates({
                "select.gw_mode": SimpleNamespace(state="eco", attributes={"options": g20_options}),
                "select.gw_ems": SimpleNamespace(state="battery_standby", attributes={"options": ["auto", "battery_standby"]}),
            }),
            services=FakeServices(),
        )
        inv = GoodWeInverter(hass_g20, {CONF_SELECT_INVERTER_MODE: "select.gw_mode", CONF_SELECT_EMS_MODE: "select.gw_ems"})
        self.assertFalse(inv.is_in_self_consumption())
        asyncio.run(inv.async_self_consumption())
        self.assertEqual(calls[0][2], {"entity_id": "select.gw_mode", "option": "general"})
        self.assertEqual(calls[1][2], {"entity_id": "select.gw_ems", "option": "auto"})

        # When already in general + auto on G20 -> is_in_self_consumption() must return True
        hass_g20.states._data["select.gw_mode"] = SimpleNamespace(state="general", attributes={"options": g20_options})
        hass_g20.states._data["select.gw_ems"] = SimpleNamespace(state="auto", attributes={"options": ["auto", "battery_standby"]})
        self.assertTrue(inv.is_in_self_consumption())

        # Case 2: Standard GoodWe ET/ES (exposes 'self_use') -> keeps using 'self_use'
        calls.clear()
        hass_et = SimpleNamespace(
            states=FakeStates({
                "select.gw_mode": SimpleNamespace(state="general", attributes={"options": ["self_use", "general", "backup"]}),
                "select.gw_ems": SimpleNamespace(state="battery_standby", attributes={"options": ["auto", "battery_standby"]}),
            }),
            services=FakeServices(),
        )
        inv_et = GoodWeInverter(hass_et, {CONF_SELECT_INVERTER_MODE: "select.gw_mode", CONF_SELECT_EMS_MODE: "select.gw_ems"})
        self.assertFalse(inv_et.is_in_self_consumption())
        asyncio.run(inv_et.async_self_consumption())
        self.assertEqual(calls[0][2], {"entity_id": "select.gw_mode", "option": "self_use"})


if __name__ == "__main__":
    unittest.main()

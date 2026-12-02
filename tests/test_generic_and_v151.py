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


if __name__ == "__main__":
    unittest.main()

"""Tests for generic semantic contracts and domain validation in Smart Storage EMS."""

import unittest
from unittest.mock import MagicMock
from datetime import datetime

from custom_components.smart_storage_ems.const import (
    CONF_BUY_PRICE_ENTITY,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_SELECT_WORK_MODE,
    CONF_INVERTER_TYPE,
    CONF_LOAD_FORECAST_ATTR,
    CONF_LOAD_FORECAST_ENTITY,
    CONF_PV_FORECAST_ATTR,
    CONF_PV_FORECAST_ENTITY,
    CONF_SENSOR_BATTERY_POWER,
    CONF_SENSOR_GRID_IMPORT,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    INVERTER_TYPE_FOXESS,
)
from custom_components.smart_storage_ems.contracts import (
    CONTRACT_REGISTRY,
    DomainType,
    EntityContract,
    get_critical_configuration_errors,
    validate_all_entities,
)
from custom_components.smart_storage_ems.load_forecast import build_rolling_load_forecast


class TestContracts(unittest.TestCase):
    """Test suite for semantic domain contracts and entity validation."""

    def test_price_sensor_in_load_forecast_detected_as_critical(self) -> None:
        """Test that connecting a tariff price sensor into load forecast is flagged as CRITICAL."""
        hass = MagicMock()
        mock_state = MagicMock()
        mock_state.state = "0.35"
        mock_state.attributes = {
            "unit_of_measurement": "PLN/kWh",
            "device_class": "monetary",
            "list": [0.35, 0.35, 0.85, 1.45] * 24,  # 96 slots of prices in zł
        }
        hass.states.get.return_value = mock_state

        config = {
            CONF_LOAD_FORECAST_ENTITY: "sensor.emhass_g13_standard_prices",
            CONF_LOAD_FORECAST_ATTR: "list",
        }

        results = validate_all_entities(hass, config)
        diag = results.get("sensor.emhass_g13_standard_prices")

        self.assertIsNotNone(diag)
        self.assertEqual(diag["status"], "CRITICAL")
        self.assertIn("Kolizja semantyczna", diag["issue"])

    def test_unrealistic_low_power_vector_flagged_as_critical(self) -> None:
        """Test that a vector with max < 15.0 W (e.g. unscaled kW or prices without unit) is CRITICAL."""
        hass = MagicMock()
        mock_state = MagicMock()
        mock_state.state = "1.2"
        mock_state.attributes = {
            "list": [0.5, 0.8, 1.2, 0.4] * 24,  # max is 1.2
        }
        hass.states.get.return_value = mock_state

        config = {
            CONF_LOAD_FORECAST_ENTITY: "sensor.custom_house_prediction",
            CONF_LOAD_FORECAST_ATTR: "list",
        }

        results = validate_all_entities(hass, config)
        diag = results.get("sensor.custom_house_prediction")

        self.assertIsNotNone(diag)
        self.assertEqual(diag["status"], "CRITICAL")
        self.assertIn("Nierealistyczne wartości", diag["issue"])

    def test_power_sensor_in_price_field_flagged_as_critical(self) -> None:
        """Test that connecting a power sensor into buy price field is flagged as CRITICAL."""
        hass = MagicMock()
        mock_state = MagicMock()
        mock_state.state = "2500"
        mock_state.attributes = {
            "unit_of_measurement": "W",
            "device_class": "power",
            "prices": [1500.0, 2500.0, 3000.0] * 16,
        }
        hass.states.get.return_value = mock_state

        config = {
            CONF_BUY_PRICE_ENTITY: "sensor.house_consumption_power",
        }

        results = validate_all_entities(hass, config)
        diag = results.get("sensor.house_consumption_power")

        self.assertIsNotNone(diag)
        self.assertEqual(diag["status"], "CRITICAL")
        self.assertTrue(
            "Kolizja semantyczna" in diag["issue"] or "Niezgodność jednostki" in diag["issue"]
        )

    def test_kw_unit_in_power_field_flagged_as_warning(self) -> None:
        """Test that kW unit on all 4 FoxESS power sensors passes with OK and auto-scaling note."""
        hass = MagicMock()
        states = {
            "sensor.foxess_pv_power": ("0.0", {"unit_of_measurement": "kW", "device_class": "power"}),
            "sensor.foxess_load_power": ("0.405", {"unit_of_measurement": "kW", "device_class": "power"}),
            "sensor.foxess_grid_import": ("0.0024", {"unit_of_measurement": "kW", "device_class": "power"}),
            "sensor.foxess_battery_power": ("0.403", {"unit_of_measurement": "kW", "device_class": "power"}),
            "sensor.foxess_soc": ("85", {"unit_of_measurement": "%", "device_class": "battery"}),
            "select.foxess_work_mode": ("Self Use", {"options": ["Self Use", "Force Charge"]}),
            "number.foxess_force_charge_power": ("3000", {"unit_of_measurement": "W"}),
        }

        def _get_state(ent_id):
            if ent_id not in states:
                return None
            val, attrs = states[ent_id]
            st = MagicMock()
            st.state = val
            st.attributes = attrs
            st.last_updated = None
            return st

        hass.states.get.side_effect = _get_state

        config = {
            CONF_INVERTER_TYPE: INVERTER_TYPE_FOXESS,
            CONF_SENSOR_SOC: "sensor.foxess_soc",
            CONF_SENSOR_PV_POWER: "sensor.foxess_pv_power",
            CONF_SENSOR_LOAD_POWER: "sensor.foxess_load_power",
            CONF_SENSOR_GRID_IMPORT: "sensor.foxess_grid_import",
            CONF_SENSOR_BATTERY_POWER: "sensor.foxess_battery_power",
            CONF_FOXESS_SELECT_WORK_MODE: "select.foxess_work_mode",
            CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER: "number.foxess_force_charge_power",
        }

        results = validate_all_entities(hass, config)
        for ent_id in (
            "sensor.foxess_pv_power",
            "sensor.foxess_load_power",
            "sensor.foxess_grid_import",
            "sensor.foxess_battery_power",
        ):
            diag = results.get(ent_id)
            self.assertIsNotNone(diag)
            self.assertEqual(diag["status"], "OK")
            self.assertIsNone(diag["issue"])
            self.assertIn("kW → W", diag["note"] or "")

        self.assertEqual(get_critical_configuration_errors(hass, config), [])

    def test_valid_entities_pass_with_status_ok(self) -> None:
        """Test that correctly configured entities pass with status OK."""
        hass = MagicMock()

        def _get_state(ent_id):
            st = MagicMock()
            if ent_id == "sensor.battery_soc":
                st.state = "85"
                st.attributes = {"unit_of_measurement": "%", "device_class": "battery"}
            elif ent_id == "sensor.pv_power":
                st.state = "4200"
                st.attributes = {"unit_of_measurement": "W", "device_class": "power"}
            elif ent_id == "sensor.load_forecast":
                st.state = "500"
                st.attributes = {"list": [450.0, 600.0, 800.0] * 16}
            return st

        hass.states.get.side_effect = _get_state

        config = {
            CONF_SENSOR_SOC: "sensor.battery_soc",
            CONF_SENSOR_PV_POWER: "sensor.pv_power",
            CONF_LOAD_FORECAST_ENTITY: "sensor.load_forecast",
        }

        results = validate_all_entities(hass, config)
        self.assertEqual(results["sensor.battery_soc"]["status"], "OK")
        self.assertEqual(results["sensor.pv_power"]["status"], "OK")
        self.assertEqual(results["sensor.load_forecast"]["status"], "OK")

    def test_load_forecast_active_failsafe_rejects_price_vector(self) -> None:
        """Test that build_rolling_load_forecast rejects price sensor and falls back to Smart Auto-Profile."""
        hass = MagicMock()
        mock_state = MagicMock()
        mock_state.state = "0.35"
        mock_state.attributes = {
            "unit_of_measurement": "PLN/kWh",
            "device_class": "monetary",
            "list": [0.35, 0.85] * 24,  # Prices in zł
        }
        hass.states.get.return_value = mock_state

        # Call load forecast with price sensor
        forecast, source = build_rolling_load_forecast(
            hass=hass,
            now_dt=datetime(2026, 11, 21, 14, 0),
            custom_entity="sensor.emhass_g13_standard_prices",
            custom_attr="list",
            horizon_steps=48,
            default_base_power=400.0,
        )

        # It must NOT return [0.35, 0.85]!
        # It must fall back to the built-in Smart Auto-Profile
        self.assertNotIn("Własny sensor", source)
        self.assertGreater(max(forecast), 200.0)  # Typical house load profile > 200 W

    def test_critical_entity_error_engages_safety_halt(self) -> None:
        """Test that bad configuration in a required/critical field triggers Safety Halt."""
        from custom_components.smart_storage_ems.contracts import get_critical_configuration_errors
        from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

        hass = MagicMock()
        mock_soc_state = MagicMock()
        mock_soc_state.state = "0.85"
        mock_soc_state.attributes = {
            "unit_of_measurement": "PLN/kWh",
            "device_class": "monetary",  # Price sensor mistakenly used for battery SoC!
        }

        def _get_st(ent_id):
            if ent_id == "sensor.emhass_prices":
                return mock_soc_state
            st = MagicMock()
            st.state = "1000"
            st.attributes = {"unit_of_measurement": "W", "device_class": "power"}
            return st

        hass.states.get.side_effect = _get_st

        config = {
            CONF_SENSOR_SOC: "sensor.emhass_prices",  # Critical error!
            CONF_SENSOR_PV_POWER: "sensor.pv_power",
            CONF_SENSOR_LOAD_POWER: "sensor.load_power",
            CONF_SENSOR_GRID_IMPORT: "sensor.grid_import",
            CONF_SENSOR_BATTERY_POWER: "sensor.battery_power",
            "select_inverter_mode": "select.goodwe_mode",
            "select_ems_mode": "select.goodwe_ems_mode",
        }

        critical_errs = get_critical_configuration_errors(hass, config)
        self.assertGreaterEqual(len(critical_errs), 1)
        self.assertEqual(critical_errs[0]["conf_key"], CONF_SENSOR_SOC)
        self.assertIn("SoC Baterii", critical_errs[0]["label"])

        # Coordinator safety halt check
        coordinator = SmartStorageCoordinator(hass, config)
        halted = not coordinator.check_critical_contracts()
        self.assertTrue(halted)
        self.assertEqual(coordinator._config_error, "Błąd konfiguracji: SoC Baterii")
        self.assertEqual(coordinator._last_ems_action, "Błąd konfiguracji: SoC Baterii")

    def test_monetary_per_kwh_unit_passes_price_contract(self) -> None:
        """PLN/kWh, zł/kWh, EUR/kWh must pass VECTOR_PRICE; pure kWh/W must still be CRITICAL."""
        from custom_components.smart_storage_ems.const import (
            CONF_BUY_PRICE_ENTITY,
            CONF_BUY_PRICE_ATTR,
            CONF_SELL_PRICE_ENTITY,
            CONF_SELL_PRICE_ATTR,
        )

        prices_vec = [0.62 + (i % 4) * 0.15 for i in range(48)]
        for valid_unit in ("PLN/kWh", "zł/kWh", "EUR/kWh", "USD/kWh"):
            hass = MagicMock()
            st = MagicMock()
            st.state = "1.25"
            st.attributes = {
                "unit_of_measurement": valid_unit,
                "device_class": "monetary",
                "list": prices_vec,
            }
            hass.states.get.return_value = st
            config = {
                CONF_BUY_PRICE_ENTITY: "sensor.pstryk_buy_48h",
                CONF_BUY_PRICE_ATTR: "list",
                CONF_SELL_PRICE_ENTITY: "sensor.pstryk_sell_48h",
                CONF_SELL_PRICE_ATTR: "list",
            }
            res = validate_all_entities(hass, config)
            self.assertEqual(res["sensor.pstryk_buy_48h"]["status"], "OK", f"Failed for {valid_unit}")
            self.assertEqual(res["sensor.pstryk_sell_48h"]["status"], "OK", f"Failed for {valid_unit}")

        # Pure energy/power units without currency/slash must still fail as CRITICAL
        for bad_unit in ("kWh", "kW", "W", "MWh"):
            hass = MagicMock()
            st = MagicMock()
            st.state = "1.25"
            st.attributes = {
                "unit_of_measurement": bad_unit,
                "list": prices_vec,
            }
            hass.states.get.return_value = st
            config = {CONF_BUY_PRICE_ENTITY: "sensor.wrong_energy", CONF_BUY_PRICE_ATTR: "list"}
            res = validate_all_entities(hass, config)
            self.assertEqual(res["sensor.wrong_energy"]["status"], "CRITICAL", f"Should reject {bad_unit}")


if __name__ == "__main__":
    unittest.main()

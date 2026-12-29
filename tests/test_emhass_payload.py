"""Unit tests for EMHASS MPC payload builder."""

from custom_components.smart_storage_ems.emhass_client import EmhassClient


def test_build_mpc_payload_length_and_types() -> None:
    """Test that payload builder correctly formats and pads arrays to horizon."""
    horizon = 96
    pv_input = [100.0, 200.0, 300.0]
    load_input = [450.0]
    buy_prices = [0.62] * 48
    sell_prices = [0.35]

    payload = EmhassClient.build_mpc_payload(
        pv_forecast=pv_input,
        load_forecast=load_input,
        buy_prices=buy_prices,
        sell_prices=sell_prices,
        soc_init=0.45,
        soc_final=0.20,
        min_soc=0.15,
        pv_now=120.0,
        load_now=510.0,
        horizon=horizon,
        cost_function="cost",
        soc_deficit_cost=0.40,
    )

    assert payload["prediction_horizon"] == horizon
    assert len(payload["pv_power_forecast"]) == horizon
    assert len(payload["load_power_forecast"]) == horizon
    assert len(payload["load_cost_forecast"]) == horizon
    assert len(payload["prod_price_forecast"]) == horizon
    assert "cost_forecast_per_deferrable_load" not in payload

    # Step 0 should have real-time injected values
    assert payload["pv_power_forecast"][0] == 120.0
    assert payload["load_power_forecast"][0] == 510.0

    # Padded tail should have defaults
    assert payload["load_power_forecast"][-1] == 400.0
    assert payload["pv_power_forecast"][-1] == 0.0

    # Float values check
    assert payload["soc_init"] == 0.45
    assert payload["battery_minimum_state_of_charge"] == 0.15
    assert payload["battery_soc_deficit_threshold"] == 0.15
    assert payload["battery_stress_cost"] == 0.15
    assert payload["battery_discharge_efficiency"] == 0.90
    assert payload["battery_charge_efficiency"] == 0.90
    assert payload["weight_battery_charge"] == 0.0
    assert payload["weight_battery_discharge"] == 0.0


def test_emhass_client_headers() -> None:
    """Test that headers include Bearer token when provided."""
    client_no_token = EmhassClient("http://localhost:5000", session=None)
    assert client_no_token._get_headers() == {"Content-Type": "application/json"}

    client_with_token = EmhassClient("http://localhost:5000", session=None, token="secret_token_123")
    assert client_with_token._get_headers() == {
        "Content-Type": "application/json",
        "Authorization": "Bearer secret_token_123",
    }


def test_build_mpc_payload_battery_and_emhass_sync_params() -> None:
    """Test optional battery capacity, max SoC, charge/discharge limits, export flag, and step."""
    payload = EmhassClient.build_mpc_payload(
        pv_forecast=[0.0] * 48,
        load_forecast=[500.0] * 48,
        buy_prices=[0.80] * 48,
        sell_prices=[0.30] * 48,
        soc_init=0.50,
        soc_final=0.95,
        min_soc=0.20,
        pv_now=0.0,
        load_now=500.0,
        horizon=48,
        battery_charge_power_max=3500.4,
        battery_discharge_power_max=5000.0,
        battery_nominal_energy_capacity_kwh=15.36,
        battery_max_soc=90.0,  # percentage input -> normalized to 0.90
        allow_battery_export=False,
        optimization_time_step=30,
    )

    assert payload["battery_charge_power_max"] == 3500
    assert payload["battery_discharge_power_max"] == 5000
    assert payload["battery_nominal_energy_capacity"] == 15360
    assert payload["battery_maximum_state_of_charge"] == 0.90
    # soc_final must be clamped to battery_maximum_state_of_charge to avoid infeasibility
    assert payload["soc_final"] == 0.90
    assert payload["set_nodischarge_to_grid"] is True
    assert payload["optimization_time_step"] == 30


def test_build_mpc_payload_omits_unset_optional_limits() -> None:
    """Unset optional battery/power fields must not be injected into EMHASS payload."""
    payload = EmhassClient.build_mpc_payload(
        pv_forecast=[0.0] * 12,
        load_forecast=[400.0] * 12,
        buy_prices=[0.70] * 12,
        sell_prices=[0.35] * 12,
        soc_init=0.50,
        soc_final=0.50,
        min_soc=0.15,
        pv_now=0.0,
        load_now=400.0,
        horizon=12,
        allow_battery_export=True,
    )

    assert "battery_charge_power_max" not in payload
    assert "battery_discharge_power_max" not in payload
    assert "battery_nominal_energy_capacity" not in payload
    assert "battery_maximum_state_of_charge" not in payload
    assert "optimization_time_step" not in payload
    assert payload["set_nodischarge_to_grid"] is False


def test_coordinator_resolve_emhass_battery_limits() -> None:
    """Test _resolve_emhass_battery_limits with explicit W, Deye A*V, and Hoymiles rated_power."""
    from custom_components.smart_storage_ems.coordinator import SmartStorageCoordinator

    class _DummyCoord:
        _resolve_emhass_battery_limits = SmartStorageCoordinator._resolve_emhass_battery_limits

        def __init__(self, cfg: dict):
            self.config = cfg

        def _get_float_state(self, entity_id, default=0.0):
            return 52.0 if entity_id == "sensor.batt_v" else default

    # Explicit W overrides inverter fallback
    c1 = _DummyCoord({
        "inverter_type": "deye",
        "max_charge_power_w": 4000,
        "max_discharge_power_w": 4500,
        "battery_capacity_kwh": 10.24,
        "battery_max_soc": 95,
        "allow_battery_export": False,
        "step_minutes": 30,
    })
    r1 = c1._resolve_emhass_battery_limits()
    assert r1["battery_charge_power_max"] == 4000.0
    assert r1["battery_discharge_power_max"] == 4500.0
    assert r1["battery_capacity_kwh"] == 10.24
    assert r1["battery_max_soc"] == 95.0
    assert r1["allow_battery_export"] is False
    assert r1["optimization_time_step"] == 30

    # Deye auto A*V fallback
    c2 = _DummyCoord({
        "inverter_type": "deye",
        "deye_sensor_battery_voltage": "sensor.batt_v",
        "deye_max_grid_charge_current": 50,
        "deye_max_discharge_current": 80,
    })
    r2 = c2._resolve_emhass_battery_limits()
    assert r2["battery_charge_power_max"] == 2600.0
    assert r2["battery_discharge_power_max"] == 4160.0

    # GoodWe / empty defaults (no NameError on DEFAULT_INVERTER_TYPE)
    c3 = _DummyCoord({})
    r3 = c3._resolve_emhass_battery_limits()
    assert r3["battery_charge_power_max"] is None
    assert r3["battery_discharge_power_max"] is None
    assert r3["allow_battery_export"] is True
    assert r3["optimization_time_step"] == 30

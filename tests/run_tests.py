#!/usr/bin/env python3
"""Standalone test runner for Smart Storage EMS."""

import sys
import asyncio
from unittest.mock import MagicMock, AsyncMock

# Fast-forward asyncio.sleep in tests
# Keep the real sleep: yield to the loop (sleep(0)) instead of replacing with a no-op
# coroutine, which would never yield and could starve asyncio.Lock waiters.
_real_sleep = asyncio.sleep
async def _fast_sleep(delay=0, result=None, *args, **kwargs):
    return await _real_sleep(0, result)
asyncio.sleep = _fast_sleep


# Setup lightweight mocks for Home Assistant environment
def callback(func):
    return func

ha_mock = MagicMock()
core_mock = MagicMock()
core_mock.callback = callback

sys.modules["homeassistant"] = ha_mock
sys.modules["homeassistant.core"] = core_mock
sys.modules["homeassistant.config_entries"] = ha_mock
sys.modules["homeassistant.const"] = ha_mock
sys.modules["homeassistant.components"] = ha_mock
sys.modules["homeassistant.components.sensor"] = ha_mock
sys.modules["homeassistant.components.binary_sensor"] = ha_mock
sys.modules["homeassistant.components.select"] = ha_mock
sys.modules["homeassistant.components.switch"] = ha_mock
sys.modules["homeassistant.components.button"] = ha_mock
sys.modules["homeassistant.helpers"] = ha_mock
sys.modules["homeassistant.helpers.selector"] = ha_mock
sys.modules["homeassistant.helpers.aiohttp_client"] = ha_mock
sys.modules["homeassistant.helpers.event"] = ha_mock
sys.modules["homeassistant.helpers.update_coordinator"] = ha_mock
sys.modules["homeassistant.helpers.restore_state"] = ha_mock
sys.modules["voluptuous"] = MagicMock()
class FakeConfigFlow:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__()
class FakeOptionsFlow:
    pass
ha_mock.ConfigFlow = FakeConfigFlow
ha_mock.OptionsFlow = FakeOptionsFlow
class FakeCoordinator:
    def __init__(self, hass, logger=None, name=None, update_interval=None):
        self.hass = hass
        self.data = {}
    def __class_getitem__(cls, item):
        return cls
    def async_update_listeners(self):
        pass

class FakeCoordinatorEntity:
    def __init__(self, coordinator=None, *args, **kwargs):
        self.coordinator = coordinator
    def __class_getitem__(cls, item):
        return cls
    async def async_added_to_hass(self):
        pass

class FakeSensorEntity:
    def __init__(self, *args, **kwargs):
        pass

class FakeBinarySensorEntity:
    def __init__(self, *args, **kwargs):
        pass

class FakeSwitchEntity:
    def __init__(self, *args, **kwargs):
        pass
    async def async_added_to_hass(self):
        pass
    def async_write_ha_state(self):
        pass

class FakeSelectEntity:
    def __init__(self, *args, **kwargs):
        pass
    async def async_added_to_hass(self):
        pass
    def async_write_ha_state(self):
        pass

class FakeButtonEntity:
    def __init__(self, *args, **kwargs):
        pass

class FakeRestoreEntity:
    def __init__(self, *args, **kwargs):
        pass
    async def async_added_to_hass(self):
        pass
    async def async_get_last_state(self):
        return None

sys.modules["homeassistant.helpers.restore_state"].RestoreEntity = FakeRestoreEntity
sys.modules["homeassistant.components.sensor"].SensorEntity = FakeSensorEntity
sys.modules["homeassistant.components.binary_sensor"].BinarySensorEntity = FakeBinarySensorEntity
sys.modules["homeassistant.components.switch"].SwitchEntity = FakeSwitchEntity
sys.modules["homeassistant.components.select"].SelectEntity = FakeSelectEntity
sys.modules["homeassistant.components.button"].ButtonEntity = FakeButtonEntity
sys.modules["homeassistant.helpers.update_coordinator"].CoordinatorEntity = FakeCoordinatorEntity

from datetime import datetime
dt_mock = MagicMock()
dt_mock.now = datetime.now
dt_mock.as_local = lambda dt: dt
ha_mock.dt = dt_mock

sys.modules["homeassistant.helpers.update_coordinator"].DataUpdateCoordinator = FakeCoordinator
sys.modules["homeassistant.helpers.update_coordinator"].CoordinatorEntity = FakeCoordinatorEntity
sys.modules["homeassistant.components.sensor"].SensorEntity = FakeSensorEntity
sys.modules["homeassistant.helpers.entity_platform"] = ha_mock
sys.modules["homeassistant.helpers.storage"] = ha_mock
sys.modules["homeassistant.util"] = ha_mock
sys.modules["homeassistant.util.dt"] = dt_mock
sys.modules["aiohttp"] = MagicMock()

sys.path.insert(0, ".")

from tests.test_emhass_payload import (
    test_build_mpc_payload_length_and_types,
    test_emhass_client_headers,
    test_build_mpc_payload_battery_and_emhass_sync_params,
    test_build_mpc_payload_omits_unset_optional_limits,
    test_coordinator_resolve_emhass_battery_limits,
)
from tests.test_import_guard import (
    test_import_guard_triggers_when_exceeding_threshold,
    test_import_guard_does_not_trigger_when_battery_empty,
    test_import_guard_does_not_trigger_when_charging,
    test_import_guard_does_not_trigger_when_reserve_hold_active,
    test_import_guard_debounce_and_spike_reset,
    test_import_guard_failed_write_does_not_commit_state,
    test_import_guard_uses_task_tracker,
    test_import_guard_cooldown_prevents_flapping,
    test_import_guard_cooldown_starts_at_write_completion,
    test_coordinator_executors_noop_during_offgrid_emergency,
    test_import_guard_c1_suppressed_c2_economic_gate,
    test_import_guard_controlled_pv_export_restore,
    test_import_guard_switch_respects_options_checkbox_over_restore_state,
    test_import_guard_skips_when_already_in_self_consumption,
)
from tests.test_polish_tariffs import (
    test_polish_holidays,
    test_g13_chain_generation,
    test_g13s_summer_and_winter_chain_generation,
    test_g12_g12r_g12n_g11_chain_generation,
)
from tests.test_season_manager import (
    test_season_manager_solar_day_transition,
    test_season_manager_afternoon_cutoff,
    test_dynamic_min_soc_frost_factor,
)
from tests.test_charging_logic import (
    test_pv_surplus_charging_keeps_self_consumption,
    test_peak_zone_blocks_grid_charging_safety_guard,
    test_cheap_valley_allows_grid_charging,
    test_g13s_price_guard_solar_window_and_peak_blocking,
    test_cheap_valley_zero_batt_holds_battery_standby,
    test_peak_zone_zero_batt_uses_self_consumption,
    test_watchdog_does_not_call_enforce_plan_when_steady,
    test_goodwe_deadband_and_export_limit_verified_once,
    test_ensure_export_limit_parameterization,
    test_inverter_write_counter_and_sensor,
    test_eeprom_writes_sensor_optional,
    test_peak_zone_blocks_grid_charging_when_reserve_holds_standby,
    test_contracts_skip_goodwe_entities_for_deye_inverter,
    test_deye_preserves_zero_export_to_load,
    test_deye_charge_restores_discharge_only_when_frozen_and_stale_import_guard,
    test_v15_c2_pv_export_import_guard_manual_hold_and_helpers,
    test_import_guard_stale_task_clears_override_and_track_task_after_unload,
)
from tests.test_pse_rce import (
    test_aggregate_15m_to_30m,
    test_aggregate_empty_returns_empty,
    test_get_rolling_rce_chain_with_tomorrow_available,
    test_get_rolling_rce_chain_when_tomorrow_missing_mirrors_today,
)
from tests.test_diagnostics import TestDiagnostics

if __name__ == "__main__":
    print("Running Smart Storage EMS unit tests...")
    test_build_mpc_payload_length_and_types()
    print("✓ test_build_mpc_payload_length_and_types passed")

    test_emhass_client_headers()
    print("✓ test_emhass_client_headers passed")

    test_build_mpc_payload_battery_and_emhass_sync_params()
    print("✓ test_build_mpc_payload_battery_and_emhass_sync_params passed")

    test_build_mpc_payload_omits_unset_optional_limits()
    print("✓ test_build_mpc_payload_omits_unset_optional_limits passed")

    test_coordinator_resolve_emhass_battery_limits()
    print("✓ test_coordinator_resolve_emhass_battery_limits passed")

    test_import_guard_triggers_when_exceeding_threshold()
    print("✓ test_import_guard_triggers_when_exceeding_threshold passed")

    test_import_guard_does_not_trigger_when_battery_empty()
    print("✓ test_import_guard_does_not_trigger_when_battery_empty passed")

    test_import_guard_does_not_trigger_when_charging()
    print("✓ test_import_guard_does_not_trigger_when_charging passed")

    test_import_guard_does_not_trigger_when_reserve_hold_active()
    print("✓ test_import_guard_does_not_trigger_when_reserve_hold_active passed")

    test_import_guard_debounce_and_spike_reset()
    test_import_guard_failed_write_does_not_commit_state()
    test_import_guard_uses_task_tracker()
    print('✓ import guard failure/tracker tests passed')
    print("✓ test_import_guard_debounce_and_spike_reset passed")

    test_import_guard_cooldown_prevents_flapping()
    print("✓ test_import_guard_cooldown_prevents_flapping passed")
    test_import_guard_cooldown_starts_at_write_completion()
    print("✓ test_import_guard_cooldown_starts_at_write_completion passed")
    test_coordinator_executors_noop_during_offgrid_emergency()
    print("✓ test_coordinator_executors_noop_during_offgrid_emergency passed")

    test_import_guard_c1_suppressed_c2_economic_gate()
    print("✓ test_import_guard_c1_suppressed_c2_economic_gate passed")

    test_import_guard_controlled_pv_export_restore()
    print("✓ test_import_guard_controlled_pv_export_restore passed")

    test_import_guard_switch_respects_options_checkbox_over_restore_state()
    print("✓ test_import_guard_switch_respects_options_checkbox_over_restore_state passed")

    test_import_guard_skips_when_already_in_self_consumption()
    print("✓ test_import_guard_skips_when_already_in_self_consumption passed")

    test_polish_holidays()
    print("✓ test_polish_holidays passed")

    test_g13_chain_generation()
    print("✓ test_g13_chain_generation passed")

    test_g13s_summer_and_winter_chain_generation()
    print("✓ test_g13s_summer_and_winter_chain_generation passed")

    test_g12_g12r_g12n_g11_chain_generation()
    print("✓ test_g12_g12r_g12n_g11_chain_generation passed")

    test_season_manager_solar_day_transition()
    print("✓ test_season_manager_solar_day_transition passed")

    test_season_manager_afternoon_cutoff()
    print("✓ test_season_manager_afternoon_cutoff passed")

    test_dynamic_min_soc_frost_factor()
    print("✓ test_dynamic_min_soc_frost_factor passed")

    test_aggregate_15m_to_30m()
    print("✓ test_aggregate_15m_to_30m passed")

    test_aggregate_empty_returns_empty()
    print("✓ test_aggregate_empty_returns_empty passed")

    test_get_rolling_rce_chain_with_tomorrow_available()
    print("✓ test_get_rolling_rce_chain_with_tomorrow_available passed")

    test_get_rolling_rce_chain_when_tomorrow_missing_mirrors_today()
    print("✓ test_get_rolling_rce_chain_when_tomorrow_missing_mirrors_today passed")

    test_pv_surplus_charging_keeps_self_consumption()
    print("✓ test_pv_surplus_charging_keeps_self_consumption passed")

    test_peak_zone_blocks_grid_charging_safety_guard()
    print("✓ test_peak_zone_blocks_grid_charging_safety_guard passed")

    test_cheap_valley_allows_grid_charging()
    print("✓ test_cheap_valley_allows_grid_charging passed")

    test_g13s_price_guard_solar_window_and_peak_blocking()
    print("✓ test_g13s_price_guard_solar_window_and_peak_blocking passed")

    test_cheap_valley_zero_batt_holds_battery_standby()
    print("✓ test_cheap_valley_zero_batt_holds_battery_standby passed")

    test_peak_zone_zero_batt_uses_self_consumption()
    print("✓ test_peak_zone_zero_batt_uses_self_consumption passed")

    test_watchdog_does_not_call_enforce_plan_when_steady()
    print("✓ test_watchdog_does_not_call_enforce_plan_when_steady passed")

    test_goodwe_deadband_and_export_limit_verified_once()
    print("✓ test_goodwe_deadband_and_export_limit_verified_once passed")

    test_ensure_export_limit_parameterization()
    print("✓ test_ensure_export_limit_parameterization passed")

    test_inverter_write_counter_and_sensor()
    print("✓ test_inverter_write_counter_and_sensor passed")

    test_eeprom_writes_sensor_optional()
    print("✓ test_eeprom_writes_sensor_optional passed")

    test_peak_zone_blocks_grid_charging_when_reserve_holds_standby()
    print("✓ test_peak_zone_blocks_grid_charging_when_reserve_holds_standby passed")

    test_contracts_skip_goodwe_entities_for_deye_inverter()
    print("✓ test_contracts_skip_goodwe_entities_for_deye_inverter passed")

    test_deye_preserves_zero_export_to_load()
    print("✓ test_deye_preserves_zero_export_to_load passed")

    test_deye_charge_restores_discharge_only_when_frozen_and_stale_import_guard()
    print("✓ test_deye_charge_restores_discharge_only_when_frozen_and_stale_import_guard passed")

    test_v15_c2_pv_export_import_guard_manual_hold_and_helpers()
    print("✓ test_v15_c2_pv_export_import_guard_manual_hold_and_helpers passed")

    test_import_guard_stale_task_clears_override_and_track_task_after_unload()
    print("✓ test_import_guard_stale_task_clears_override_and_track_task_after_unload passed")

    import asyncio
    asyncio.run(TestDiagnostics().test_async_get_config_entry_diagnostics())
    print("✓ test_async_get_config_entry_diagnostics passed")

    from tests.test_deye_driver import (
        test_deye_power_to_amperes_conversion,
        test_deye_hold_battery,
        test_deye_self_consumption,
        test_deye_force_charge,
        test_deye_preserves_350a_discharge_current_on_startup_and_restore,
        test_deye_high_current_charge_respects_entity_max_attribute,
        test_deye_tou_soc_hold_eps_safe,
        test_deye_configured_max_discharge_and_grid_charge_caps,
        test_deye_offgrid_unlocks_frozen_discharge_current,
        test_coordinator_offgrid_unlock_and_battery_export_block,
        test_offgrid_enforce_plan_no_deadlock_and_reactive_listener,
        test_deye_tou_soc_restores_dynamic_min_soc_after_restart,
        test_select_operation_mode_restore_entity,
        test_decision_economics_flat_weekend_and_48h_lookahead,
        test_external_min_soc_sensor_storm_fallback_and_mpc_trigger,
        test_config_flow_safe_float_and_zero_static_sell_price,
        test_deye_hold_to_charge_restores_discharge_current_no_attribute_error,
        test_deye_grid_charge_select_program_1_charging_lifecycle,
        test_deye_grid_charge_select_case_insensitive_and_invalid_guard,
        test_deye_grid_charge_select_contract_accepts_select_and_switch,
    )
    test_deye_power_to_amperes_conversion()
    test_deye_hold_battery()
    test_deye_self_consumption()
    test_deye_force_charge()
    test_deye_preserves_350a_discharge_current_on_startup_and_restore()
    test_deye_high_current_charge_respects_entity_max_attribute()
    test_deye_tou_soc_hold_eps_safe()
    test_deye_configured_max_discharge_and_grid_charge_caps()
    test_deye_offgrid_unlocks_frozen_discharge_current()
    test_coordinator_offgrid_unlock_and_battery_export_block()
    test_offgrid_enforce_plan_no_deadlock_and_reactive_listener()
    test_deye_tou_soc_restores_dynamic_min_soc_after_restart()
    test_select_operation_mode_restore_entity()
    test_decision_economics_flat_weekend_and_48h_lookahead()
    test_external_min_soc_sensor_storm_fallback_and_mpc_trigger()
    test_config_flow_safe_float_and_zero_static_sell_price()
    test_deye_hold_to_charge_restores_discharge_current_no_attribute_error()
    test_deye_grid_charge_select_program_1_charging_lifecycle()
    test_deye_grid_charge_select_case_insensitive_and_invalid_guard()
    test_deye_grid_charge_select_contract_accepts_select_and_switch()
    print("✓ TestDeyeDriver (ToU SOC hold + dynamic Min SoC restore, select program_1_charging, select RestoreEntity, flat weekend econ, external Min SoC, Issue #6 safe_float) passed")

    from tests.test_hoymiles_driver import (
        test_hoymiles_power_to_percent,
        test_hoymiles_hold_battery,
        test_hoymiles_self_consumption,
        test_hoymiles_force_charge,
        test_hoymiles_charge_keeps_user_discharge_limit,
        test_hoymiles_offgrid_restores_remembered_discharge_limit,
        test_hoymiles_cloud_modes_and_step_quantization,
        test_hoymiles_cloud_reserve_soc_hold_and_restore,
        test_hoymiles_esphome_watt_unit_and_clamp,
        test_hoymiles_unmatched_select_option_no_invalid_write,
        test_hoymiles_observer_mode_zero_writes,
    )
    test_hoymiles_power_to_percent()
    test_hoymiles_hold_battery()
    test_hoymiles_self_consumption()
    test_hoymiles_force_charge()
    test_hoymiles_charge_keeps_user_discharge_limit()
    test_hoymiles_offgrid_restores_remembered_discharge_limit()
    test_hoymiles_cloud_modes_and_step_quantization()
    test_hoymiles_cloud_reserve_soc_hold_and_restore()
    test_hoymiles_esphome_watt_unit_and_clamp()
    test_hoymiles_unmatched_select_option_no_invalid_write()
    test_hoymiles_observer_mode_zero_writes()
    print("✓ TestHoymilesDriver (Modbus + Cloud modes, step/W quantization, Reserve-SoC HOLD, off-grid, observer) passed")

    from tests.test_sofar_driver import (
        test_sofar_hold_battery,
        test_sofar_self_consumption,
        test_sofar_force_charge,
        test_sofar_force_export,
        test_sofar_optional_power_entities_no_safety_halt,
        test_sofar_driver_without_power_entities,
        test_sofar_commit_button_pressed_only_on_change,
        test_sofar_force_export_negative_min_attribute,
        test_invert_grid_import_sign,
        test_sofar_g3_bidirectional_window_charge_export_hold,
        test_sofar_standby_prevention_and_button_contract,
        test_sofar_passive_timeout_diagnostic_warning,
    )
    test_sofar_hold_battery()
    test_sofar_self_consumption()
    test_sofar_force_charge()
    test_sofar_force_export()
    test_sofar_optional_power_entities_no_safety_halt()
    test_sofar_driver_without_power_entities()
    test_sofar_commit_button_pressed_only_on_change()
    test_sofar_force_export_negative_min_attribute()
    test_invert_grid_import_sign()
    test_sofar_g3_bidirectional_window_charge_export_hold()
    test_sofar_standby_prevention_and_button_contract()
    test_sofar_passive_timeout_diagnostic_warning()
    print("✓ TestSofarDriver (hold, self-use, force charge, force export, optional power entities) passed")

    from tests.test_dynamic_parser import (
        test_nordpool_raw_today_tomorrow,
        test_entsoe_prices_today,
        test_tibber_today_tomorrow,
        test_octopus_30min_rates,
        test_nordpool_flat_today_24h,
        test_scalar_fallback,
        test_rce_pse_15min_prices_start_dtime_and_rce_pln,
        test_mwh_unit_scales_to_kwh,
        test_explicit_attr_unit_prod_price_forecasts,
        test_solcast_tuple_detailed_forecast,
        test_timed_48h_horizon_mirrors_previous_day_for_d2,
        test_timed_48h_horizon_mirrors_d0_when_d1_missing,
        test_midnight_float_array_48h_mirrors_d1_into_d2,
    )
    test_nordpool_raw_today_tomorrow()
    test_entsoe_prices_today()
    test_tibber_today_tomorrow()
    test_octopus_30min_rates()
    test_nordpool_flat_today_24h()
    test_scalar_fallback()
    test_rce_pse_15min_prices_start_dtime_and_rce_pln()
    test_mwh_unit_scales_to_kwh()
    test_explicit_attr_unit_prod_price_forecasts()
    test_solcast_tuple_detailed_forecast()
    test_timed_48h_horizon_mirrors_previous_day_for_d2()
    test_timed_48h_horizon_mirrors_d0_when_d1_missing()
    test_midnight_float_array_48h_mirrors_d1_into_d2()
    print("✓ TestDynamicPriceParser (Nord Pool, ENTSO-E, Tibber, Octopus, RCE PSE, MWh, tuple Solcast, 48h D+2 mirror) passed")
    from tests.test_foxess_driver import (
        test_foxess_hold_battery,
        test_foxess_self_consumption,
        test_foxess_force_charge,
        test_foxess_force_export,
        test_foxess_unit_conversion_kw_and_w_passthrough,
        test_foxess_missing_unit_inference_and_legacy_magicmock,
        test_foxess_unsupported_unit_blocks_writes,
        test_foxess_bounds_clamping_step_snapping_and_corrupt_bounds,
        test_foxess_invalid_and_non_positive_power_rejected,
        test_foxess_kw_deadband_hysteresis,
        test_foxess_force_charge_priority_order_and_fallback,
        test_foxess_force_discharge_priority_order_and_fallback,
        test_foxess_unknown_select_options_no_blind_fallback,
        test_foxess_case_insensitive_select_deduplication,
        test_foxess_ensure_export_limit_w_kw_caching_and_unavailable,
        test_foxess_observer_mode_zero_writes,
        test_foxess_unavailable_unknown_missing_entities,
        test_foxess_legacy_config_backward_compatibility,
        test_foxess_exit_force_discharge_and_is_in_self_consumption,
        test_foxess_r1_mode_transition_deadlock_fixed,
        test_foxess_r1_legacy_missing_power_register_mode_fallback,
        test_foxess_r1_partial_failure_and_zero_snap_abort,
        test_foxess_r1_decimal_deadband_boundary_alignment,
        test_foxess_r1_positive_min_val_effective_zero,
        test_foxess_r1_verified_export_limit_escalation,
        test_foxess_r1_detect_power_unit_and_mapping_proxy,
        test_foxess_r1_snap_and_clamp_edge_cases,
        test_foxess_r1_match_option_blank_and_nonfinite_state,
        test_foxess_ha_wiring_contracts_config_flow_and_translations,
    )
    test_foxess_hold_battery()
    test_foxess_self_consumption()
    test_foxess_force_charge()
    test_foxess_force_export()
    test_foxess_unit_conversion_kw_and_w_passthrough()
    test_foxess_missing_unit_inference_and_legacy_magicmock()
    test_foxess_unsupported_unit_blocks_writes()
    test_foxess_bounds_clamping_step_snapping_and_corrupt_bounds()
    test_foxess_invalid_and_non_positive_power_rejected()
    test_foxess_kw_deadband_hysteresis()
    test_foxess_force_charge_priority_order_and_fallback()
    test_foxess_force_discharge_priority_order_and_fallback()
    test_foxess_unknown_select_options_no_blind_fallback()
    test_foxess_case_insensitive_select_deduplication()
    test_foxess_ensure_export_limit_w_kw_caching_and_unavailable()
    test_foxess_observer_mode_zero_writes()
    test_foxess_unavailable_unknown_missing_entities()
    test_foxess_legacy_config_backward_compatibility()
    test_foxess_exit_force_discharge_and_is_in_self_consumption()
    test_foxess_r1_mode_transition_deadlock_fixed()
    test_foxess_r1_legacy_missing_power_register_mode_fallback()
    test_foxess_r1_partial_failure_and_zero_snap_abort()
    test_foxess_r1_decimal_deadband_boundary_alignment()
    test_foxess_r1_positive_min_val_effective_zero()
    test_foxess_r1_verified_export_limit_escalation()
    test_foxess_r1_detect_power_unit_and_mapping_proxy()
    test_foxess_r1_snap_and_clamp_edge_cases()
    test_foxess_r1_match_option_blank_and_nonfinite_state()
    test_foxess_ha_wiring_contracts_config_flow_and_translations()
    print("✓ TestFoxessDriver (4 legacy + 15 edge-case + 9 Review-1 + HA wiring tests) passed")

    from tests.test_solax_driver import (
        test_solax_hold_battery,
        test_solax_self_consumption,
        test_solax_force_charge,
        test_solax_force_export,
    )
    test_solax_hold_battery()
    test_solax_self_consumption()
    test_solax_force_charge()
    test_solax_force_export()
    print("✓ TestSolaxDriver (hold, self-use, force charge, force export in Amps) passed")


    from tests.test_contracts import TestContracts
    tc = TestContracts()
    tc.test_price_sensor_in_load_forecast_detected_as_critical()
    tc.test_unrealistic_low_power_vector_flagged_as_critical()
    tc.test_power_sensor_in_price_field_flagged_as_critical()
    tc.test_kw_unit_in_power_field_flagged_as_warning()
    tc.test_valid_entities_pass_with_status_ok()
    tc.test_load_forecast_active_failsafe_rejects_price_vector()
    tc.test_critical_entity_error_engages_safety_halt()
    tc.test_monetary_per_kwh_unit_passes_price_contract()
    tc.test_load_forecast_kwh_summary_with_power_list_accepted()
    tc.test_goodwe_watchdog_tick_standby_prevention_no_attribute_error()
    print("✓ TestContracts (all 10 contract, PLN/kWh price unit, kWh summary forecast, standby prevention & safety halt tests) passed")

    from tests.test_load_observer import (
        test_calculate_percentile_basic,
        test_aggregate_states_to_slots,
        test_load_observer_sensor_attributes,
        test_load_observer_watchdog_trigger_and_error_handling,
    )
    test_calculate_percentile_basic()
    test_aggregate_states_to_slots()
    test_load_observer_sensor_attributes()
    test_load_observer_watchdog_trigger_and_error_handling()
    print("✓ TestLoadObserver (P85 percentile calculation, slot aggregation, watchdog trigger & error retry) passed")
    from tests.test_schedule_manager import (
        test_schedule_keyword_matching_and_word_boundaries,
        test_schedule_evaluate_input_boolean,
        test_schedule_fallback_to_free_days_when_empty,
    )
    test_schedule_keyword_matching_and_word_boundaries()
    test_schedule_evaluate_input_boolean()
    test_schedule_fallback_to_free_days_when_empty()
    print("✓ TestScheduleManager (archetypes, regex word boundaries, boolean helper, holiday fallback) passed")

    from tests.test_generic_and_v151 import TestV151Features
    tv151 = TestV151Features()
    tv151.test_generic_inverter_factory_and_zero_writes()
    tv151.test_load_observer_kw_conversion_and_modbus_glitch_filter()
    tv151.test_load_observer_utc_to_local_conversion()
    tv151.test_goodwe_g20_general_mode_fallback()
    print("✓ TestV151Features (GenericInverter zero-write HAL, LoadObserver kW/Modbus/UTC, GoodWe G20 fallback) passed")

    from tests.test_device_info import (
        test_build_device_info_fields,
        test_all_platforms_attach_device_info_without_has_entity_name,
        test_migrate_entities_binds_orphans_to_service_device,
    )
    test_build_device_info_fields()
    test_all_platforms_attach_device_info_without_has_entity_name()
    test_migrate_entities_binds_orphans_to_service_device()
    print("✓ TestDeviceInfo (shared service DeviceInfo across all 5 platforms, entity_ids preserved) passed")

    from tests.test_observer_offgrid import (
        test_inverter_hardware_gate_blocks_all_driver_writes_in_observer_mode,
        test_observer_mode_import_guard_makes_no_inverter_writes,
        test_observer_mode_offgrid_enforce_plan_makes_no_inverter_writes,
        test_normal_mode_offgrid_enforce_plan_calls_failsafe,
        test_observer_mode_offgrid_listener_makes_no_inverter_writes,
        test_normal_mode_offgrid_listener_calls_failsafe,
        test_observer_mode_blocks_direct_executor_wrappers,
    )
    test_observer_mode_offgrid_enforce_plan_makes_no_inverter_writes()
    test_normal_mode_offgrid_enforce_plan_calls_failsafe()
    test_observer_mode_offgrid_listener_makes_no_inverter_writes()
    test_normal_mode_offgrid_listener_calls_failsafe()
    test_observer_mode_blocks_direct_executor_wrappers()
    test_observer_mode_import_guard_makes_no_inverter_writes()
    test_inverter_hardware_gate_blocks_all_driver_writes_in_observer_mode()
    print("✓ TestObserverOffgridNoWrites (observer mode: zero inverter writes on off-grid) passed")

    from tests.test_energy_ledger import (
        test_hourly_netting_cancels_intrahour_import_and_export,
        test_raw_mode_without_hourly_netting_keeps_import_and_export_separate,
        test_restart_persistence_preserves_exact_snapshot_without_jump,
        test_weighted_buy_price_cheap_share_and_cycles_across_hours,
        test_offgrid_and_waiting_prices_excluded_from_accounting,
        test_day_and_month_rollover_resets_counters,
    )
    test_hourly_netting_cancels_intrahour_import_and_export()
    test_raw_mode_without_hourly_netting_keeps_import_and_export_separate()
    test_restart_persistence_preserves_exact_snapshot_without_jump()
    test_weighted_buy_price_cheap_share_and_cycles_across_hours()
    test_offgrid_and_waiting_prices_excluded_from_accounting()
    test_day_and_month_rollover_resets_counters()
    print("✓ TestEnergyLedger (hourly netting, restart persistence, weighted price, cheap share, cycles & rollover) passed")

    from tests.test_power_units_kw import (
        test_power_units_helpers,
        test_contracts_kw_scaling_and_unit_rejections,
        test_coordinator_kw_power_import_guard_ledger_and_diagnostics,
        test_binary_sensor_pv_surplus_with_kw_sensors,
        test_load_observer_mapping_proxy_and_unit_precedence,
        test_forecasts_kw_scaling_no_double_scale_slot0,
    )
    test_power_units_helpers()
    test_contracts_kw_scaling_and_unit_rejections()
    test_coordinator_kw_power_import_guard_ledger_and_diagnostics()
    test_binary_sensor_pv_surplus_with_kw_sensors()
    test_load_observer_mapping_proxy_and_unit_precedence()
    test_forecasts_kw_scaling_no_double_scale_slot0()
    print("✓ TestPowerUnitsKW (power_units, contracts, coordinator, binary_sensor, load_observer, forecasts) passed")


    print("\nAll unit tests passed successfully!")



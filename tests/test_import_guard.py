"""Unit tests for ImportGuard."""

from unittest.mock import MagicMock
from custom_components.smart_storage_ems.guards.import_guard import ImportGuard


def test_import_guard_triggers_when_exceeding_threshold() -> None:
    """Test that import guard triggers self-consumption when import > threshold (duration=0)."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
    )

    # Battery has capacity (60% > 15%), not charging, import = 450W > 300W
    triggered = guard.check_and_enforce(
        current_import_w=450.0,
        battery_soc_pct=60.0,
        min_soc_pct=15.0,
        p_batt_forecast=0.0,
    )

    assert triggered is True
    assert guard._trigger_count == 1
    assert hass_mock.async_create_task.called


def test_import_guard_does_not_trigger_when_battery_empty() -> None:
    """Test that guard does NOT intervene if battery is at or below minimum SoC."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
    )

    # Battery empty (15% <= 15%)
    triggered = guard.check_and_enforce(
        current_import_w=500.0,
        battery_soc_pct=15.0,
        min_soc_pct=15.0,
        p_batt_forecast=0.0,
    )

    assert triggered is False
    assert guard._trigger_count == 0


def test_import_guard_does_not_trigger_when_charging() -> None:
    """Test that guard does NOT intervene if EMHASS is actively charging the battery."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
    )

    # Battery charging (p_batt_forecast = -2500W < -20W)
    triggered = guard.check_and_enforce(
        current_import_w=2800.0,
        battery_soc_pct=40.0,
        min_soc_pct=15.0,
        p_batt_forecast=-2500.0,
    )

    assert triggered is False
    assert guard._trigger_count == 0


def test_import_guard_does_not_trigger_when_reserve_hold_active() -> None:
    """Test that guard does NOT intervene if physical battery reserve hold is active."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
    )

    # Battery at 41%, physical reserve hold is active (within hysteresis buffer)
    triggered = guard.check_and_enforce(
        current_import_w=600.0,
        battery_soc_pct=41.0,
        min_soc_pct=40.0,
        p_batt_forecast=0.0,
        reserve_hold_active=True,
    )

    assert triggered is False
    assert guard._trigger_count == 0


def test_import_guard_debounce_and_spike_reset() -> None:
    """Brief spikes shorter than duration must be ignored; sustained breach triggers."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=15,
        cooldown=300,
    )

    # t=100: spike starts -> pending, not triggered
    assert guard.check_and_enforce(600.0, 50.0, 42.0, now_ts=100.0) is False
    assert guard.has_pending_breach is True
    # t=110: still only 10s (< 15s) -> not triggered
    assert guard.check_and_enforce(650.0, 50.0, 42.0, now_ts=110.0) is False
    # t=112: drops below threshold -> resets timer
    assert guard.check_and_enforce(150.0, 50.0, 42.0, now_ts=112.0) is False
    assert guard.has_pending_breach is False

    # t=200: new sustained breach starts
    assert guard.check_and_enforce(800.0, 50.0, 42.0, now_ts=200.0) is False
    assert guard.check_and_enforce(1900.0, 50.0, 42.0, now_ts=214.0) is False
    # t=215: >= 15s continuous -> triggers!
    assert guard.check_and_enforce(1950.0, 50.0, 42.0, now_ts=215.0) is True
    assert guard._trigger_count == 1
    assert guard.active_override is True


def test_import_guard_cooldown_prevents_flapping() -> None:
    """After triggering, cooldown suppresses repeated triggers for cooldown seconds."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=15,
        cooldown=300,
    )

    assert guard.check_and_enforce(1000.0, 50.0, 42.0, now_ts=100.0) is False
    assert guard.check_and_enforce(1000.0, 50.0, 42.0, now_ts=115.0) is True
    assert guard.is_in_cooldown(now_ts=200.0) is True

    # Even sustained breach during cooldown must NOT re-trigger
    assert guard.check_and_enforce(1500.0, 50.0, 42.0, now_ts=200.0) is False
    assert guard.check_and_enforce(1500.0, 50.0, 42.0, now_ts=250.0) is False
    assert guard._trigger_count == 1

    # After cooldown (115 + 300 = 415) -> can trigger again after duration
    assert guard.is_in_cooldown(now_ts=416.0) is False
    assert guard.check_and_enforce(1500.0, 50.0, 42.0, now_ts=416.0) is False
    assert guard.check_and_enforce(1500.0, 50.0, 42.0, now_ts=431.0) is True
    assert guard._trigger_count == 2


def test_import_guard_c1_suppressed_c2_economic_gate() -> None:
    """C1 cheap valley standby suppresses guard; C2 PV export allows guard only if buy_now > valley_breakeven."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
        cooldown=300,
    )

    # C1 (cheap valley standby): must NOT trigger
    assert (
        guard.check_and_enforce(
            current_import_w=1200.0,
            battery_soc_pct=60.0,
            min_soc_pct=42.0,
            cheap_valley_hold_active=True,
            now_ts=10.0,
        )
        is False
    )

    # C2 (PV export standby) when buy_now (0.70) <= valley_breakeven (0.77): economically worse to use battery -> block
    assert (
        guard.check_and_enforce(
            current_import_w=1200.0,
            battery_soc_pct=60.0,
            min_soc_pct=42.0,
            pv_export_hold_active=True,
            buy_price_now=0.70,
            valley_breakeven_price=0.77,
            now_ts=20.0,
        )
        is False
    )

    # C2 (PV export standby) when buy_now (0.90) > valley_breakeven (0.77): triggers!
    assert (
        guard.check_and_enforce(
            current_import_w=1200.0,
            battery_soc_pct=50.0,
            min_soc_pct=42.0,
            pv_export_hold_active=True,
            buy_price_now=0.90,
            valley_breakeven_price=0.77,
            now_ts=30.0,
        )
        is True
    )
    assert guard._trigger_count == 1


def test_import_guard_controlled_pv_export_restore() -> None:
    """Controlled restore to C2 requires cooldown elapsed AND 180s of stable PV surplus >= 500W."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
        cooldown=300,
    )

    assert guard.check_and_enforce(1500.0, 50.0, 42.0, pv_export_hold_active=True, now_ts=100.0) is True
    # Still in cooldown at t=200
    assert guard.can_restore_pv_export(pv_w=3200.0, load_w=1100.0, now_ts=200.0) is False
    # Cooldown ended at t=401 -> starts surplus stability timer
    assert guard.can_restore_pv_export(pv_w=3200.0, load_w=1100.0, now_ts=401.0) is False
    # At t=500 (99s < 180s) -> not yet
    assert guard.can_restore_pv_export(pv_w=3200.0, load_w=1100.0, now_ts=500.0) is False
    # At t=581 (180s elapsed) -> restores!
    assert guard.can_restore_pv_export(pv_w=3200.0, load_w=1100.0, now_ts=581.0) is True
    assert guard.active_override is False


def test_import_guard_switch_respects_options_checkbox_over_restore_state() -> None:
    """Options checkbox CONF_ENABLE_IMPORT_GUARD=False must NOT be overwritten by stale RestoreEntity 'on' state."""
    import asyncio
    from unittest.mock import AsyncMock
    from custom_components.smart_storage_ems.const import CONF_ENABLE_IMPORT_GUARD
    from custom_components.smart_storage_ems.switch import SmartStorageImportGuardSwitch

    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    coord = MagicMock()
    coord.import_guard = ImportGuard(hass_mock, inverter_mock, "sensor.import_power", threshold=300.0, duration=0)
    coord.import_guard.set_enabled(False)

    entry = MagicMock()
    entry.entry_id = "test_entry"
    entry.options = {CONF_ENABLE_IMPORT_GUARD: False}

    sw = SmartStorageImportGuardSwitch(coord, entry)
    stale_state = MagicMock()
    stale_state.state = "on"
    sw.async_get_last_state = AsyncMock(return_value=stale_state)

    asyncio.run(sw.async_added_to_hass())
    assert coord.import_guard.enabled is False
    assert sw.is_on is False


def test_import_guard_skips_when_already_in_self_consumption() -> None:
    """ImportGuard must NOT falsely trigger when inverter is already in self_use / auto mode."""
    hass_mock = MagicMock()
    inverter_mock = MagicMock()
    inverter_mock.is_in_self_consumption.return_value = True
    guard = ImportGuard(
        hass=hass_mock,
        inverter=inverter_mock,
        import_sensor="sensor.import_power",
        threshold=300.0,
        duration=0,
    )

    triggered = guard.check_and_enforce(
        current_import_w=950.0,
        battery_soc_pct=63.0,
        min_soc_pct=49.0,
        p_batt_forecast=900.0,
    )
    assert triggered is False
    assert guard._trigger_count == 0
    assert not hass_mock.async_create_task.called



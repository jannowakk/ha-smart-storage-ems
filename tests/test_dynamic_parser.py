"""Tests for universal Zero-YAML dynamic price sensor parser."""

from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock

from custom_components.smart_storage_ems.tariffs.dynamic_parser import parse_dynamic_price_sensor


def _tz():
    return timezone(timedelta(hours=1))


def test_nordpool_raw_today_tomorrow():
    now_dt = datetime(2026, 12, 11, 22, 15, tzinfo=_tz())
    raw_today = [
        {"start": f"2026-12-11T{h:02d}:00:00+01:00", "end": f"2026-12-11T{(h+1)%24:02d}:00:00+01:00", "value": round(0.10 + h * 0.01, 2)}
        for h in range(24)
    ]
    raw_tomorrow = [
        {"start": f"2026-12-12T{h:02d}:00:00+01:00", "end": f"2026-12-12T{(h+1)%24:02d}:00:00+01:00", "value": round(0.50 + h * 0.01, 2)}
        for h in range(24)
    ]
    state = MagicMock(state="0.32", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=8)
    assert len(res) == 8
    # 22:00, 22:30 -> 0.32; 23:00, 23:30 -> 0.33; 00:00, 00:30 -> 0.50; 01:00, 01:30 -> 0.51
    assert res == [0.32, 0.32, 0.33, 0.33, 0.5, 0.5, 0.51, 0.51], f"Got {res}"


def test_entsoe_prices_today():
    now_dt = datetime(2026, 12, 11, 10, 30, tzinfo=_tz())
    prices_today = [
        {"time": f"2026-12-11T{h:02d}:00:00+01:00", "price": round(0.20 + h * 0.02, 2)}
        for h in range(24)
    ]
    state = MagicMock(state="0.40", attributes={"prices_today": prices_today, "prices_tomorrow": []})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=4)
    # 10:30 -> 0.40, 11:00 -> 0.42, 11:30 -> 0.42, 12:00 -> 0.44
    assert res == [0.4, 0.42, 0.42, 0.44], f"Got {res}"


def test_tibber_today_tomorrow():
    now_dt = datetime(2026, 12, 11, 23, 0, tzinfo=_tz())
    today = [{"startsAt": "2026-12-11T23:00:00+01:00", "total": 0.15}]
    tomorrow = [{"startsAt": "2026-12-12T00:00:00+01:00", "total": 0.09}]
    state = MagicMock(state="0.15", attributes={"today": today, "tomorrow": tomorrow})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=4)
    assert res == [0.15, 0.15, 0.09, 0.09], f"Got {res}"


def test_octopus_30min_rates():
    now_dt = datetime(2026, 12, 11, 8, 0, tzinfo=_tz())
    rates = [
        {"start": "2026-12-11T08:00:00+01:00", "end": "2026-12-11T08:30:00+01:00", "value_inc_vat": 0.28},
        {"start": "2026-12-11T08:30:00+01:00", "end": "2026-12-11T09:00:00+01:00", "value_inc_vat": 0.24},
    ]
    state = MagicMock(state="0.28", attributes={"rates": rates})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=2)
    assert res == [0.28, 0.24], f"Got {res}"


def test_nordpool_flat_today_24h():
    now_dt = datetime(2026, 12, 11, 1, 30, tzinfo=_tz())
    today = [round(0.1 * i, 2) for i in range(24)]
    state = MagicMock(state="0.1", attributes={"today": today, "tomorrow": []})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=4)
    # 01:30 -> 0.1, 02:00 -> 0.2, 02:30 -> 0.2, 03:00 -> 0.3
    assert res == [0.1, 0.2, 0.2, 0.3], f"Got {res}"


def test_scalar_fallback():
    now_dt = datetime(2026, 12, 11, 8, 0, tzinfo=_tz())
    state = MagicMock(state="0.75", attributes={})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=4)
    assert res == [0.75, 0.75, 0.75, 0.75], f"Got {res}"


def test_rce_pse_15min_prices_start_dtime_and_rce_pln():
    """Polish 'Rynkowa Cena Energii' integration (sensor.rce_pse_cena): 15-min slots with start_dtime + rce_pln."""
    now_dt = datetime(2026, 12, 23, 22, 10, tzinfo=_tz())
    prices = [
        {"dtime": "2026-12-23 22:15:00", "start_dtime": "2026-12-23 22:00:00", "rce_pln": 0.60},
        {"dtime": "2026-12-23 22:30:00", "start_dtime": "2026-12-23 22:15:00", "rce_pln": 0.64},
        {"dtime": "2026-12-23 22:45:00", "start_dtime": "2026-12-23 22:30:00", "rce_pln": 0.50},
        {"dtime": "2026-12-23 23:00:00", "start_dtime": "2026-12-23 22:45:00", "rce_pln": 0.54},
        {"dtime": "2026-12-23 23:15:00", "start_dtime": "2026-12-23 23:00:00", "rce_pln": 0.40},
        {"dtime": "2026-12-23 23:30:00", "start_dtime": "2026-12-23 23:15:00", "rce_pln": 0.44},
    ]
    state = MagicMock(state="0.61", attributes={"unit_of_measurement": "PLN/kWh", "prices": tuple(prices)})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=4)
    # 22:00 -> avg(0.60, 0.64)=0.62, 22:30 -> avg(0.50, 0.54)=0.52, 23:00 -> avg(0.40, 0.44)=0.42, 23:30 -> pad 0.42
    assert res == [0.62, 0.52, 0.42, 0.42], f"Got {res}"


def test_mwh_unit_scales_to_kwh():
    now_dt = datetime(2026, 12, 23, 10, 0, tzinfo=_tz())
    prices = [
        {"start_dtime": "2026-12-23 10:00:00", "rce_pln": 450.0},
        {"start_dtime": "2026-12-23 10:30:00", "rce_pln": 520.0},
    ]
    state = MagicMock(state="450", attributes={"unit_of_measurement": "PLN/MWh", "prices": prices})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=2)
    assert res == [0.45, 0.52], f"Got {res}"


def test_explicit_attr_unit_prod_price_forecasts():
    now_dt = datetime(2026, 12, 23, 22, 0, tzinfo=_tz())
    forecasts = (
        {"date": "2026-12-23T22:00:00+01:00", "unit_prod_price": "0.53"},
        {"date": "2026-12-23T22:30:00+01:00", "unit_prod_price": "0.49"},
    )
    state = MagicMock(state="0.53", attributes={"unit_prod_price_forecasts": forecasts})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=2, explicit_attr="unit_prod_price_forecasts")
    assert res == [0.53, 0.49], f"Got {res}"


def test_solcast_tuple_detailed_forecast():
    """Solcast detailedForecast returned as tuple (older/certain HA Solcast versions) must parse cleanly."""
    from custom_components.smart_storage_ems.pv_forecast import build_rolling_pv_forecast

    now_dt = datetime(2026, 12, 23, 10, 0, tzinfo=_tz())
    df_today = (
        {"period_start": datetime(2026, 12, 23, 10, 0, tzinfo=_tz()), "pv_estimate": 1.2, "pv_estimate10": 0.8},
        {"period_start": datetime(2026, 12, 23, 10, 30, tzinfo=_tz()), "pv_estimate": None, "pv_estimate10": 0.9},
        {"period_start": datetime(2026, 12, 23, 11, 0, tzinfo=_tz()), "pv_estimate": 1.5, "pv_estimate10": 1.0},
    )
    sol_state = MagicMock(state="2.796", attributes={"detailedForecast": df_today})
    hass = MagicMock()
    hass.states.get.side_effect = lambda eid: sol_state if eid == "sensor.solcast_today" else None

    forecast, source = build_rolling_pv_forecast(
        hass=hass,
        solcast_today="sensor.solcast_today",
        now_dt=now_dt,
        horizon_steps=3,
    )
    assert source == "Solcast", f"Expected Solcast, got {source}"
    assert forecast == [1200.0, 900.0, 1500.0], f"Got {forecast}"


def test_timed_48h_horizon_mirrors_previous_day_for_d2():
    """Midnight-aligned D+0/D+1 sensor at 15:10 must mirror D+1 time-of-day into D+2 instead of flat-filling 23:30."""
    now_dt = datetime(2026, 12, 27, 15, 10, tzinfo=_tz())
    prices = []
    # D+0 (2026-12-27): 48 slots
    for slot in range(48):
        h, m = divmod(slot * 30, 60)
        prices.append({"start": f"2026-12-27 {h:02d}:{m:02d}:00", "cena": round(0.10 + slot * 0.01, 4)})
    # D+1 (2026-12-28): 48 slots (night cheap 0.19 at 23:30, daytime expensive 0.90 at 10:00)
    for slot in range(48):
        h, m = divmod(slot * 30, 60)
        p = 0.90 if 14 <= slot < 44 else 0.1921
        prices.append({"start": f"2026-12-28 {h:02d}:{m:02d}:00", "cena": p})

    state = MagicMock(state="0.94", attributes={"prices": prices})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=96)
    assert len(res) == 96
    # Slot 0 is 27.12 15:00 (slot 30 of D+0 -> 0.40)
    assert res[0] == 0.40, f"Got {res[0]}"
    # Slot 65 is 28.12 23:30 (last slot of D+1 -> 0.1921)
    assert res[65] == 0.1921, f"Got {res[65]}"
    # Slot 66 is 29.12 00:00 -> mirrors 28.12 00:00 (0.1921)
    assert res[66] == 0.1921, f"Got {res[66]}"
    # Slot 86 is 29.12 10:00 (66 + 20) -> MUST mirror 28.12 10:00 (0.90), NOT 28.12 23:30 (0.1921)
    assert res[86] == 0.90, f"Expected D+1 daytime mirror 0.90, got {res[86]}"
    # Slot 95 is 29.12 14:30 -> mirrors 28.12 14:30 (0.90)
    assert res[95] == 0.90, f"Expected D+1 daytime mirror 0.90, got {res[95]}"


def test_timed_48h_horizon_mirrors_d0_when_d1_missing():
    """Before tomorrow's prices are published, D+0 profile must mirror into both D+1 and D+2."""
    now_dt = datetime(2026, 12, 27, 10, 0, tzinfo=_tz())
    prices = [
        {"start": f"2026-12-27 {h:02d}:00:00", "price": 0.95 if 7 <= h < 22 else 0.20}
        for h in range(24)
    ]
    state = MagicMock(state="0.95", attributes={"prices": prices})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=96)
    assert len(res) == 96
    # 27.12 10:00 (slot 0) -> 0.95
    assert res[0] == 0.95
    # 28.12 02:00 (slot 32) -> mirrors 27.12 02:00 -> 0.20
    assert res[32] == 0.20
    # 28.12 12:00 (slot 52) -> mirrors 27.12 12:00 -> 0.95
    assert res[52] == 0.95
    # 29.12 02:00 (slot 80) -> mirrors 27.12 02:00 -> 0.20
    assert res[80] == 0.20
    # 29.12 09:30 (slot 95) -> mirrors 27.12 09:30 -> 0.95
    assert res[95] == 0.95


def test_midnight_float_array_48h_mirrors_d1_into_d2():
    """Nord Pool flat today/tomorrow arrays at 15:00 must mirror tomorrow into D+2 instead of flat-filling 23:00."""
    now_dt = datetime(2026, 12, 27, 15, 0, tzinfo=_tz())
    today = [0.80 if 7 <= h < 22 else 0.25 for h in range(24)]
    tomorrow = [0.92 if 7 <= h < 22 else 0.18 for h in range(24)]
    state = MagicMock(state="0.80", attributes={"today": today, "tomorrow": tomorrow})
    res = parse_dynamic_price_sensor(state, now_dt, horizon=96)
    assert len(res) == 96
    # Slot 66 is 29.12 00:00 -> 0.18
    assert res[66] == 0.18
    # Slot 86 is 29.12 10:00 -> 0.92 (mirrored from tomorrow 10:00, not 0.18!)
    assert res[86] == 0.92


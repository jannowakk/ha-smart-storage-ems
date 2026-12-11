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

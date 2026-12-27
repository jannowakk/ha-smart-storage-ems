"""Universal Zero-YAML parser for Home Assistant dynamic electricity price sensors.

Supports out-of-the-box attribute formats from:
- Nord Pool (raw_today / raw_tomorrow, today / tomorrow)
- ENTSO-E (prices_today / prices_tomorrow)
- Tibber (today / tomorrow with startsAt / total)
- Octopus Energy UK (rates with start / value_inc_vat)
- EPEX Spot / Awattar / Amber (data / forecasts with start_time / price_per_kwh / per_kwh)
- Pstryk / generic flat arrays (list / prices)
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

_LOGGER = logging.getLogger(__name__)


def _parse_iso(val: Any, fallback_tz: Any) -> datetime | None:
    """Parse an ISO timestamp string or datetime object."""
    if isinstance(val, datetime):
        return val if val.tzinfo is not None else val.replace(tzinfo=fallback_tz)
    if not isinstance(val, str) or not val:
        return None
    try:
        dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
        if dt.tzinfo is None and fallback_tz is not None:
            dt = dt.replace(tzinfo=fallback_tz)
        return dt
    except (ValueError, TypeError):
        return None


def _extract_dict_entry(item: dict[str, Any], fallback_tz: Any) -> tuple[datetime | None, float | None]:
    """Extract (start_dt, price) from a dictionary entry across common HA price integrations."""
    ts_raw = (
        item.get("start")
        or item.get("startsAt")
        or item.get("start_time")
        or item.get("start_dtime")
        or item.get("time")
        or item.get("date")
        or item.get("datetime")
        or item.get("dtime")
        or item.get("dtime_utc")
        or item.get("timestamp")
        or item.get("from")
    )
    price_raw = None
    for key in (
        "value",
        "price",
        "total",
        "value_inc_vat",
        "price_per_kwh",
        "per_kwh",
        "rce_pln",
        "unit_prod_price",
        "unit_load_cost",
        "cena",
        "kwh",
        "spot_price",
        "tariff",
    ):
        if key in item and item[key] is not None:
            price_raw = item[key]
            break

    if price_raw is None:
        return None, None
    try:
        price = float(price_raw)
    except (ValueError, TypeError):
        return None, None

    dt = _parse_iso(ts_raw, fallback_tz)
    return dt, price


def _lookup_slot_price(
    entries_sorted: list[tuple[datetime, float]],
    target_start: datetime,
    step_minutes: int,
) -> float | None:
    """Find the price covering the 30-minute slot starting at target_start."""
    target_end = target_start + timedelta(minutes=30)

    # Collect entries that fall inside [target_start, target_end) (for 15-min or 30-min native steps)
    in_slot = [p for dt, p in entries_sorted if target_start <= dt < target_end]
    if in_slot:
        return round(sum(in_slot) / len(in_slot), 4)

    # Otherwise find the active interval covering target_start (e.g. 60-min native steps)
    for dt, p in entries_sorted:
        if dt <= target_start < dt + timedelta(minutes=step_minutes):
            return round(p, 4)

    return None


def _slice_timed_entries(
    entries: list[tuple[datetime, float]],
    now_dt: datetime,
    horizon: int,
) -> list[float]:
    """Resample timestamped (start_dt, price) pairs into 30-minute slots starting at now_dt."""
    if not entries:
        return []

    entries_sorted = sorted(entries, key=lambda x: x[0])
    # Determine native step duration from consecutive entries (default 60 min)
    step_minutes = 60
    if len(entries_sorted) >= 2:
        diffs = [
            int(round((entries_sorted[i + 1][0] - entries_sorted[i][0]).total_seconds() / 60.0))
            for i in range(min(10, len(entries_sorted) - 1))
            if (entries_sorted[i + 1][0] - entries_sorted[i][0]).total_seconds() > 0
        ]
        if diffs:
            step_minutes = min(diffs)

    minute_slot = 30 if now_dt.minute >= 30 else 0
    slot_start = now_dt.replace(minute=minute_slot, second=0, microsecond=0)

    result: list[float] = []
    for i in range(horizon):
        cur_start = slot_start + timedelta(minutes=30 * i)
        price = _lookup_slot_price(entries_sorted, cur_start, step_minutes)

        # When horizon extends beyond published day-ahead prices (e.g. D+2 or unpublished D+1),
        # mirror the same time-of-day profile from the most recent available day instead of
        # flat-filling with the last 23:30 night price.
        if price is None:
            for day_back in (1, 2):
                mirrored = _lookup_slot_price(
                    entries_sorted,
                    cur_start - timedelta(days=day_back),
                    step_minutes,
                )
                if mirrored is not None:
                    price = mirrored
                    break

        if price is not None:
            result.append(price)
        elif result:
            result.append(result[-1])

    return result


def _slice_midnight_float_array(
    today_vals: list[float],
    tomorrow_vals: list[float],
    now_dt: datetime,
    horizon: int,
) -> list[float]:
    """Convert midnight-aligned float arrays (24h/48h/96h per day) into 30-min rolling window."""
    if not today_vals:
        return []

    def expand_day(vals: list[float]) -> list[float]:
        n = len(vals)
        if n == 24:
            # 60-min -> 30-min (duplicate each hour)
            out: list[float] = []
            for v in vals:
                out.extend([v, v])
            return out
        if n == 96:
            # 15-min -> 30-min (average pairs)
            return [(vals[i] + vals[i + 1]) / 2.0 for i in range(0, 96, 2)]
        return list(vals)

    day0 = expand_day(today_vals)
    day1 = expand_day(tomorrow_vals) if tomorrow_vals else list(day0)
    combined = day0 + day1

    slot_idx = now_dt.hour * 2 + (1 if now_dt.minute >= 30 else 0)
    # Mirror D+1 profile into D+2+ so rolling 48h horizon never flat-fills with 23:30 price
    if day1:
        while len(combined) < slot_idx + horizon:
            combined.extend(day1)
    sliced = combined[slot_idx : slot_idx + horizon]
    if sliced and len(sliced) < horizon:
        sliced.extend([sliced[-1]] * (horizon - len(sliced)))
    return [round(float(x), 4) for x in sliced]


def _parse_list_or_dicts(raw: Any, now_dt: datetime, horizon: int) -> list[float]:
    """Parse either a list/tuple of dicts (with timestamps) or a flat list/tuple of numbers."""
    if not isinstance(raw, (list, tuple)) or not raw:
        return []
    if isinstance(raw[0], dict):
        timed: list[tuple[datetime, float]] = []
        flat: list[float] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            dt, price = _extract_dict_entry(item, now_dt.tzinfo)
            if price is None:
                continue
            if dt is not None:
                timed.append((dt, price))
            flat.append(price)
        if timed:
            return _slice_timed_entries(timed, now_dt, horizon)
        return [round(p, 4) for p in flat[:horizon]]

    floats: list[float] = []
    for x in raw:
        try:
            floats.append(float(x))
        except (ValueError, TypeError):
            continue
    return [round(p, 4) for p in floats[:horizon]]


def parse_dynamic_price_sensor(
    state_obj: Any,
    now_dt: datetime,
    horizon: int = 96,
    explicit_attr: str | None = None,
) -> list[float]:
    """Auto-detect and parse dynamic electricity prices from any Home Assistant sensor state.

    Returns a list of 30-minute prices starting from the current slot (length <= horizon),
    or an empty list if nothing could be parsed.
    """
    if state_obj is None:
        return []

    attrs = getattr(state_obj, "attributes", None) or {}
    attr_clean = (explicit_attr or "").strip()
    raw_unit = attrs.get("unit_of_measurement")
    scale = 0.001 if (isinstance(raw_unit, str) and "/mwh" in raw_unit.lower()) else 1.0

    def _apply_scale(vals: list[float]) -> list[float]:
        if scale == 1.0:
            return vals
        return [round(v * scale, 4) for v in vals]

    # 1. Explicit attribute requested by user (if not empty / 'auto')
    if attr_clean and attr_clean.lower() != "auto" and attr_clean in attrs:
        parsed = _parse_list_or_dicts(attrs[attr_clean], now_dt, horizon)
        if parsed:
            return _apply_scale(parsed)

    # 2. Paired today + tomorrow dict attributes (Nord Pool raw_today/raw_tomorrow, ENTSO-E prices_today/prices_tomorrow, Tibber today/tomorrow)
    for today_key, tomorrow_key in (
        ("raw_today", "raw_tomorrow"),
        ("prices_today", "prices_tomorrow"),
        ("today", "tomorrow"),
    ):
        t_val = attrs.get(today_key)
        tm_val = attrs.get(tomorrow_key)
        if isinstance(t_val, (list, tuple)) and t_val:
            if isinstance(t_val[0], dict):
                combined_dicts = list(t_val) + (list(tm_val) if isinstance(tm_val, (list, tuple)) else [])
                parsed = _parse_list_or_dicts(combined_dicts, now_dt, horizon)
                if parsed:
                    return _apply_scale(parsed)
            else:
                try:
                    t_floats = [float(x) for x in t_val if x is not None]
                    tm_floats = [float(x) for x in tm_val if x is not None] if isinstance(tm_val, (list, tuple)) else []
                    if t_floats:
                        return _apply_scale(_slice_midnight_float_array(t_floats, tm_floats, now_dt, horizon))
                except (ValueError, TypeError):
                    pass

    # 3. Single list/dict attributes (Octopus rates, EPEX data, Amber forecasts, RCE PSE prices, generic list/prices)
    for key in ("rates", "data", "forecasts", "prices", "list", "values"):
        if key in attrs and isinstance(attrs[key], (list, tuple)) and attrs[key]:
            parsed = _parse_list_or_dicts(attrs[key], now_dt, horizon)
            if parsed:
                return _apply_scale(parsed)

    # 4. Fallback to scalar state if numeric
    try:
        scalar = float(state_obj.state) * scale
        return [round(scalar, 4)] * horizon
    except (ValueError, TypeError, AttributeError):
        return []

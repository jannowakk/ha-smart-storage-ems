"""Shared support-diagnostics helpers for Smart Storage EMS (v1 / v2 / v3).

Pure-Python, zero Home Assistant runtime dependency so it can be unit-tested offline
and shared identically across all three lines.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import re
from typing import Any, Callable


_LOCAL_IP_RE = re.compile(
    r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}"
    r"|192\.168\.\d{1,3}\.\d{1,3}"
    r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
)
_BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9._\-+/=]{8,}", re.IGNORECASE)
_SECRET_KV_RE = re.compile(
    r"((?:api_token|license_token|token|password|passwd|secret|api_key)\s*[=:]\s*)['\"]?[^\s,'\"}\]]+['\"]?",
    re.IGNORECASE,
)
_URL_CRED_RE = re.compile(r"(https?://)([^:@/\s]+):([^@/\s]+)@")


def anonymize_support_text(text: str) -> str:
    """Mask private LAN IPs, tokens, and URL credentials for safe public sharing."""
    if not text:
        return ""
    out = _LOCAL_IP_RE.sub("<LAN_IP>", str(text))
    out = _BEARER_RE.sub(r"\1<REDACTED>", out)
    out = _SECRET_KV_RE.sub(r"\1<REDACTED>", out)
    out = _URL_CRED_RE.sub(r"\1<USER>:<PASS>@", out)
    return out


def _extract_hhmm(raw_date: Any, fallback_dt: datetime | None, idx: int, dt_hours: float) -> str:
    if isinstance(raw_date, str) and len(raw_date) >= 16:
        m = re.search(r"(\d{2}:\d{2})", raw_date)
        if m:
            return m.group(1)
    if fallback_dt is not None:
        t = fallback_dt + timedelta(hours=idx * dt_hours)
        return t.strftime("%H:%M")
    total_min = int(round(idx * dt_hours * 60)) % (24 * 60)
    return f"{total_min // 60:02d}:{total_min % 60:02d}"


def build_plan_timeline(
    forecasts: list[dict[str, Any]] | None = None,
    p_batt_list: list[float] | None = None,
    soc_list: list[float] | None = None,
    mode_list: list[str] | None = None,
    start_dt: datetime | None = None,
    dt_hours: float = 0.5,
    max_hours: float = 24.0,
) -> list[str]:
    """Compress a 24h forecast into 4-8 human-readable phase strings.

    Example:
        "23:00-05:00 STANDBY (65->65%)"
        "05:00-07:00 CHARGE 3.2kW (65->100%)"
        "07:00-13:00 AUTO (100->42%)"
    """
    rows: list[tuple[str, str, float, float | None]] = []
    max_slots = max(1, int(round(max_hours / max(0.05, dt_hours))))

    if forecasts:
        for i, item in enumerate(forecasts[:max_slots]):
            if not isinstance(item, dict):
                continue
            p_b = float(item.get("p_batt", item.get("p_batt_forecast", 0.0)) or 0.0)
            soc_raw = item.get("soc", item.get("soc_batt_forecast"))
            soc_v = float(soc_raw) if soc_raw is not None else None
            if soc_v is not None and soc_v <= 1.05:
                soc_v *= 100.0
            mode_raw = str(item.get("inverter_mode") or "").upper()
            if not mode_raw:
                if p_b < -100.0:
                    mode_raw = "CHARGE"
                elif p_b > 100.0:
                    mode_raw = "AUTO"
                else:
                    mode_raw = "STANDBY"
            elif "CHARGE" in mode_raw:
                mode_raw = "CHARGE"
            elif "EXPORT" in mode_raw or "DISCHARGE" in mode_raw:
                mode_raw = "EXPORT"
            elif "STANDBY" in mode_raw or "HOLD" in mode_raw:
                mode_raw = "STANDBY"
            else:
                mode_raw = "AUTO"
            hhmm = _extract_hhmm(item.get("date"), start_dt, i, dt_hours)
            rows.append((hhmm, mode_raw, p_b, soc_v))
    elif p_batt_list:
        n = min(len(p_batt_list), max_slots)
        for i in range(n):
            p_b = float(p_batt_list[i] or 0.0)
            soc_v = None
            if soc_list and i < len(soc_list) and soc_list[i] is not None:
                soc_v = float(soc_list[i])
                if soc_v <= 1.05:
                    soc_v *= 100.0
            mode_raw = str(mode_list[i]).upper() if (mode_list and i < len(mode_list)) else ""
            if not mode_raw:
                mode_raw = "CHARGE" if p_b < -100.0 else ("AUTO" if p_b > 100.0 else "STANDBY")
            elif "CHARGE" in mode_raw:
                mode_raw = "CHARGE"
            elif "STANDBY" in mode_raw or "HOLD" in mode_raw:
                mode_raw = "STANDBY"
            else:
                mode_raw = "AUTO"
            hhmm = _extract_hhmm(None, start_dt, i, dt_hours)
            rows.append((hhmm, mode_raw, p_b, soc_v))

    if not rows:
        return []

    phases: list[dict[str, Any]] = []
    for idx, (hhmm, mode, p_b, soc_v) in enumerate(rows):
        if not phases or phases[-1]["mode"] != mode:
            phases.append({
                "start": hhmm,
                "end_idx": idx + 1,
                "mode": mode,
                "powers": [p_b],
                "soc_start": soc_v,
                "soc_end": soc_v,
            })
        else:
            phases[-1]["end_idx"] = idx + 1
            phases[-1]["powers"].append(p_b)
            if soc_v is not None:
                if phases[-1]["soc_start"] is None:
                    phases[-1]["soc_start"] = soc_v
                phases[-1]["soc_end"] = soc_v

    out: list[str] = []
    for idx_p, ph in enumerate(phases[:10]):
        if idx_p + 1 < len(phases):
            end_hhmm = phases[idx_p + 1]["start"]
        else:
            end_hhmm = _extract_hhmm(None, start_dt, ph["end_idx"], dt_hours)
        avg_abs_kw = sum(abs(x) for x in ph["powers"]) / max(1, len(ph["powers"])) / 1000.0
        pwr_str = f" {avg_abs_kw:.1f}kW" if ph["mode"] in ("CHARGE", "EXPORT") and avg_abs_kw >= 0.1 else ""
        if ph["soc_start"] is not None and ph["soc_end"] is not None:
            soc_str = f" ({ph['soc_start']:.0f}->{ph['soc_end']:.0f}%)"
        else:
            soc_str = ""
        out.append(f"{ph['start']}-{end_hhmm} {ph['mode']}{pwr_str}{soc_str}")
    return out


def build_tariff_day_context(
    now_dt: datetime,
    tariff_mode: str,
    buy_prices: list[float] | None,
    sell_prices: list[float] | None = None,
    is_free_day_fn: Callable[[Any], bool] | None = None,
    schedule_archetype: str | None = None,
) -> dict[str, Any]:
    """Build explicit tariff + day-type context to diagnose holiday/weekend/tariff issues."""
    today = now_dt.date()
    is_wknd = today.weekday() >= 5
    is_free = bool(is_free_day_fn(today)) if is_free_day_fn else is_wknd
    if is_wknd:
        day_type = "Weekend"
    elif is_free:
        day_type = "Swieto PL (taryfa wolna)"
    elif schedule_archetype == "weekend_wolne":
        day_type = "Roboczy G13/OSD (kalendarz: urlop/wolne)"
    else:
        day_type = "Roboczy"

    buy_now = round(float(buy_prices[0]), 3) if (buy_prices and buy_prices[0] is not None) else None
    sell_now = round(float(sell_prices[0]), 3) if (sell_prices and sell_prices[0] is not None) else None
    valid_buys = [float(p) for p in (buy_prices or []) if p is not None]
    min_buy = min(valid_buys) if valid_buys else None
    max_buy = max(valid_buys) if valid_buys else None
    zone = "stala"
    if buy_now is not None and min_buy is not None and max_buy is not None and max_buy > min_buy * 1.05:
        if buy_now <= min_buy * 1.05:
            zone = "tania_dolina"
        elif buy_now >= max_buy * 0.95:
            zone = "szczyt"
        else:
            zone = "posrednia"

    return {
        "tariff": str(tariff_mode or "unknown"),
        "day_type": day_type,
        "zone": zone,
        "buy_now_pln": buy_now,
        "sell_now_pln": sell_now,
        "buy_min_pln": round(min_buy, 3) if min_buy is not None else None,
        "buy_max_pln": round(max_buy, 3) if max_buy is not None else None,
        "archetype": schedule_archetype,
    }


def check_battery_power_sign(
    samples: list[tuple[float, float, float]],
    invert_battery_power: bool = False,
) -> dict[str, str] | None:
    """Detect inverted battery power sign from recent (ts_epoch, soc_pct, p_batt_w) samples.

    Convention in SSE: p_batt_w > 0 = discharging (SoC falling), p_batt_w < 0 = charging (SoC rising).
    """
    if not samples or len(samples) < 3:
        return None
    t0, soc0, _ = samples[0]
    t1, soc1, _ = samples[-1]
    if (t1 - t0) < 600.0:  # need at least 10 min span
        return None
    delta_soc = soc1 - soc0
    avg_p = sum(s[2] for s in samples) / len(samples)
    if delta_soc >= 2.0 and avg_p > 300.0:
        return {
            "id": "battery_power_sign_inverted",
            "severity": "error",
            "detail": (
                f"SoC wzroslo o +{delta_soc:.1f}% w {int((t1 - t0) / 60)} min, "
                f"a moc baterii wynosi +{avg_p:.0f}W (znak rozladowania) — "
                f"przelacz opcje invert_battery_power (obecnie: {invert_battery_power})."
            ),
        }
    if delta_soc <= -2.0 and avg_p < -300.0:
        return {
            "id": "battery_power_sign_inverted",
            "severity": "error",
            "detail": (
                f"SoC spadlo o {delta_soc:.1f}% w {int((t1 - t0) / 60)} min, "
                f"a moc baterii wynosi {avg_p:.0f}W (znak ladowania) — "
                f"przelacz opcje invert_battery_power (obecnie: {invert_battery_power})."
            ),
        }
    return None


def check_readback_drift(
    last_action: str | None,
    inverter_readback: dict[str, Any] | None,
    observer_only_mode: bool = False,
) -> dict[str, str] | None:
    """Detect when inverter mode readback contradicts the active SSE command (e.g. external TOU/automation)."""
    if observer_only_mode or not last_action or not inverter_readback:
        return None
    act = str(last_action).lower()
    rb_states = " ".join(
        str(v.get("state", "") if isinstance(v, dict) else v).lower()
        for v in inverter_readback.values()
    )
    if not rb_states.strip():
        return None

    # SSE wants Standby/Hold or Force Charge, but inverter reports plain self_use / general / auto-only
    if ("standby" in act or "oszczedzanie" in act or "oszczędzanie" in act) and (
        "self_use" in rb_states and "charge_battery" not in rb_states and "eco" not in rb_states and "hold" not in rb_states
    ):
        return {
            "id": "inverter_readback_drift",
            "severity": "warning",
            "detail": (
                f"EMS oczekuje '{last_action}', ale falownik raportuje tryb self_use — "
                "sprawdz, czy zewnetrzny harmonogram TOU / aplikacja falownika / inna automatyzacja nie nadpisuje trybu."
            ),
        }
    if ("ładowanie" in act or "ladowanie" in act or "charge" in act) and (
        "self_use" in rb_states and "charge" not in rb_states and "eco_charge" not in rb_states and "force" not in rb_states
    ):
        return {
            "id": "inverter_readback_drift",
            "severity": "warning",
            "detail": (
                f"EMS oczekuje '{last_action}', ale falownik raportuje tryb self_use zamiast ladowania — "
                "sprawdz uprawnienia zapisu / zewnetrzne harmonogramy falownika."
            ),
        }
    return None

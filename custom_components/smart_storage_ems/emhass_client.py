"""EMHASS REST API Client for Smart Storage EMS."""

import json
import logging
from datetime import datetime
from typing import Any
import aiohttp

from .const import (
    BATTERY_CHARGE_EFFICIENCY,
    BATTERY_DISCHARGE_EFFICIENCY,
    LCOS_PLN_PER_KWH,
)

_LOGGER = logging.getLogger(__name__)


class EmhassClient:
    """Client for communicating with EMHASS service."""

    def __init__(
        self,
        base_url: str,
        session: aiohttp.ClientSession,
        token: str | None = None,
    ) -> None:
        """Initialize the EMHASS client."""
        # In Docker / HAOS, localhost can resolve to IPv6 ::1 where EMHASS is not listening.
        # Normalize localhost to 127.0.0.1 for maximum network reliability.
        clean_url = base_url.rstrip("/").replace("://localhost", "://127.0.0.1")
        self._base_url = clean_url
        self._session = session
        self._token = token.strip() if token else None
        self._last_error: dict[str, Any] | None = None

    def _get_headers(self) -> dict[str, str]:
        """Build request headers with optional Bearer token."""
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    async def async_run_mpc_optimization(self, payload: dict[str, Any]) -> bool:
        """Send naive-mpc-optim request to EMHASS."""
        url = f"{self._base_url}/action/naive-mpc-optim"
        _LOGGER.debug("Sending MPC optimization request to %s", url)
        try:
            async with self._session.post(
                url,
                data=json.dumps(payload),
                headers=self._get_headers(),
                timeout=aiohttp.ClientTimeout(total=90),
            ) as response:
                if response.status in (200, 201):
                    _LOGGER.info("EMHASS MPC optimization completed successfully")
                    self._last_error = None
                    return True
                text = await response.text()
                _LOGGER.error("EMHASS MPC failed (status %s): %s", response.status, text)
                self._last_error = {
                    "timestamp": datetime.now().isoformat(),
                    "action": "naive-mpc-optim",
                    "status": response.status,
                    "error": text[:300],
                }
                return False
        except Exception as err:
            _LOGGER.error("Failed to connect to EMHASS at %s: %s", url, err)
            self._last_error = {
                "timestamp": datetime.now().isoformat(),
                "action": "naive-mpc-optim",
                "status": None,
                "error": str(err),
            }
            return False

    async def async_publish_data(self) -> bool:
        """Trigger EMHASS to publish latest MPC results to Home Assistant."""
        url = f"{self._base_url}/action/publish-data"
        _LOGGER.debug("Sending publish-data request to %s", url)
        try:
            async with self._session.post(
                url,
                data=json.dumps({}),
                headers=self._get_headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                if response.status in (200, 201):
                    _LOGGER.info("EMHASS published data successfully")
                    return True
                text = await response.text()
                _LOGGER.error("EMHASS publish-data failed (status %s): %s", response.status, text)
                self._last_error = {
                    "timestamp": datetime.now().isoformat(),
                    "action": "publish-data",
                    "status": response.status,
                    "error": text[:300],
                }
                return False
        except Exception as err:
            _LOGGER.error("Failed to connect to EMHASS publish at %s: %s", url, err)
            self._last_error = {
                "timestamp": datetime.now().isoformat(),
                "action": "publish-data",
                "status": None,
                "error": str(err),
            }
            return False

    @staticmethod
    def build_mpc_payload(
        pv_forecast: list[float],
        load_forecast: list[float],
        buy_prices: list[float],
        sell_prices: list[float],
        soc_init: float,
        soc_final: float,
        min_soc: float,
        pv_now: float,
        load_now: float,
        horizon: int = 96,
        cost_function: str = "cost",
        soc_deficit_cost: float = 0.4,
        battery_stress_cost: float = LCOS_PLN_PER_KWH,
        battery_charge_power_max: float | None = None,
        battery_discharge_power_max: float | None = None,
        battery_nominal_energy_capacity_kwh: float | None = None,
        battery_max_soc: float | None = None,
        allow_battery_export: bool | None = None,
        optimization_time_step: int | None = None,
    ) -> dict[str, Any]:
        """Build standard MPC payload for EMHASS."""
        # Trim or pad lists to match horizon
        def _normalize(data: list[float], default_val: float) -> list[float]:
            res = [round(float(x), 2) for x in data[:horizon]]
            if len(res) < horizon:
                res.extend([round(default_val, 2)] * (horizon - len(res)))
            return res

        pv_list = _normalize(pv_forecast, 0.0)
        load_list = _normalize(load_forecast, 400.0)
        buy_list = _normalize(buy_prices, 0.65)
        sell_list = _normalize(sell_prices, 0.40)

        # Inject real-time values for step 0
        if pv_list:
            pv_list[0] = round(pv_now, 2)
        if load_list:
            load_list[0] = round(load_now, 2)

        norm_max_soc: float | None = None
        if battery_max_soc is not None:
            raw_max = float(battery_max_soc)
            if raw_max > 1.0:
                raw_max /= 100.0
            if raw_max > 0.0:
                norm_max_soc = max(max(min_soc, 0.50), min(1.0, raw_max))

        effective_soc_final = soc_final
        if norm_max_soc is not None and effective_soc_final > norm_max_soc:
            effective_soc_final = norm_max_soc

        payload: dict[str, Any] = {
            "pv_forecast_method": "list",
            "pv_power_forecast": pv_list,
            "load_power_forecast": load_list,
            "prod_price_forecast": sell_list,
            "load_cost_forecast": buy_list,
            "soc_init": round(soc_init, 2),
            "soc_final": round(effective_soc_final, 2),
            "prediction_horizon": horizon,
            "weight_battery_charge": 0.0,
            "weight_battery_discharge": 0.0,
            "battery_discharge_efficiency": BATTERY_DISCHARGE_EFFICIENCY,
            "battery_charge_efficiency": BATTERY_CHARGE_EFFICIENCY,
            "battery_stress_cost": round(battery_stress_cost, 2),
            "costfun": cost_function,
            "battery_soc_deficit_cost": round(soc_deficit_cost, 2),
            "battery_soc_deficit_threshold": round(min_soc, 2),
            "pv_now": round(pv_now, 2),
            "load_now": round(load_now, 2),
            "battery_minimum_state_of_charge": round(min_soc, 2),
        }

        if battery_charge_power_max is not None and float(battery_charge_power_max) > 0:
            payload["battery_charge_power_max"] = int(round(float(battery_charge_power_max)))
        if battery_discharge_power_max is not None and float(battery_discharge_power_max) > 0:
            payload["battery_discharge_power_max"] = int(round(float(battery_discharge_power_max)))
        if battery_nominal_energy_capacity_kwh is not None and float(battery_nominal_energy_capacity_kwh) > 0:
            payload["battery_nominal_energy_capacity"] = int(
                round(float(battery_nominal_energy_capacity_kwh) * 1000.0)
            )
        if norm_max_soc is not None:
            payload["battery_maximum_state_of_charge"] = round(norm_max_soc, 2)
        if allow_battery_export is not None:
            payload["set_nodischarge_to_grid"] = not bool(allow_battery_export)
        if optimization_time_step is not None and int(optimization_time_step) > 0:
            payload["optimization_time_step"] = int(optimization_time_step)

        return payload

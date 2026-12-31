"""Config flow for Smart Storage EMS integration."""

from typing import Any
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_BASE_MIN_SOC,
    CONF_BINARY_SENSOR_OFFGRID,
    CONF_INVERT_BATTERY_POWER,
    DEFAULT_INVERT_BATTERY_POWER,
    CONF_INVERT_GRID_IMPORT,
    DEFAULT_INVERT_GRID_IMPORT,
    CONF_INVERT_OFFGRID_SENSOR,
    DEFAULT_INVERT_OFFGRID_SENSOR,
    CONF_BUY_PRICE_ATTR,
    CONF_BUY_PRICE_ENTITY,
    CONF_BUY_PRICE_STATIC,
    CONF_COST_FUNCTION,
    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
    CONF_DEYE_HOLD_MODE,
    CONF_DEYE_MAX_DISCHARGE_CURRENT,
    CONF_DEYE_MAX_GRID_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
    CONF_DEYE_NUMBER_TOU_SOC,
    CONF_DEYE_SELECT_WORK_MODE,
    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
    CONF_DEYE_SWITCH_GRID_CHARGE,
    CONF_DEYE_SWITCH_SELL_SOLAR,
    DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_DEYE_HOLD_MODE,
    DEYE_HOLD_MODE_DISCHARGE_CURRENT,
    DEYE_HOLD_MODE_TOU_SOC,
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
    CONF_HOYMILES_RATED_POWER,
    CONF_HOYMILES_SELECT_EMS_MODE,
    DEFAULT_HOYMILES_RATED_POWER,
    CONF_SOFAR_BUTTON_COMMIT,
    CONF_SOFAR_NUMBER_CHARGE_POWER,
    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
    CONF_SOFAR_SELECT_WORK_MODE,
    CONF_FOXESS_SELECT_WORK_MODE,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
    CONF_FOXESS_NUMBER_MIN_SOC,
    CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT,
    INVERTER_TYPE_FOXESS,
    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
    CONF_SOLAX_SELECT_MANUAL_MODE,
    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
    CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE,
    DEFAULT_SOLAX_BATTERY_NOMINAL_VOLTAGE,
    INVERTER_TYPE_SOLAX,
    INVERTER_TYPE_GENERIC,
    CONF_EMHASS_TOKEN,
    CONF_EMHASS_URL,
    CONF_ENABLE_EEPROM_COUNTER,
    CONF_OBSERVER_ONLY_MODE,
    DEFAULT_OBSERVER_ONLY_MODE,
    CONF_ALLOW_BATTERY_EXPORT,
    DEFAULT_ALLOW_BATTERY_EXPORT,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_MAX_SOC,
    CONF_MAX_CHARGE_POWER_W,
    CONF_MAX_DISCHARGE_POWER_W,
    CONF_ENABLE_IMPORT_GUARD,
    CONF_ENABLE_PRICE_GUARD,
    DEFAULT_ENABLE_PRICE_GUARD,
    CONF_G11_PRICE,
    CONF_G12_PRICE_OFFPEAK,
    CONF_G12_PRICE_PEAK,
    CONF_G13_PRICE_T1,
    CONF_G13_PRICE_T2,
    CONF_G13_PRICE_T3,
    CONF_G13S_PRICE_DAY_OFFPEAK,
    CONF_G13S_PRICE_NIGHT,
    CONF_G13S_PRICE_PEAK,
    CONF_HORIZON_STEPS,
    CONF_IMPORT_GUARD_DURATION,
    CONF_IMPORT_GUARD_THRESHOLD,
    CONF_INVERTER_TYPE,
    CONF_LOAD_FORECAST_ATTR,
    CONF_LOAD_FORECAST_ENTITY,
    CONF_LOAD_PROFILE_STATIC,
    CONF_SCHEDULE_ENTITY,
    CONF_KEYWORDS_DAY_SHIFT,
    CONF_KEYWORDS_NIGHT_SHIFT,
    CONF_KEYWORDS_OFF_DAY,
    CONF_KEYWORDS_HOME_OFFICE,
    DEFAULT_KEYWORDS_DAY_SHIFT,
    DEFAULT_KEYWORDS_NIGHT_SHIFT,
    DEFAULT_KEYWORDS_OFF_DAY,
    DEFAULT_KEYWORDS_HOME_OFFICE,
    CONF_MIN_EXPORT_LIMIT,
    CONF_NUMBER_EMS_POWER_LIMIT,
    CONF_NUMBER_EXPORT_LIMIT,
    CONF_OPENMETEO_D3,
    CONF_OPENMETEO_TODAY,
    CONF_OPENMETEO_TOMORROW,
    CONF_OUTSIDE_TEMP_ENTITY,
    CONF_PSE_RCE_MULTIPLIER,
    CONF_PV_ENERGY_TODAY_ENTITY,
    CONF_PV_ENERGY_TOMORROW_ENTITY,
    CONF_PV_ENERGY_THRESHOLD,
    CONF_PV_FORECAST_ATTR,
    CONF_PV_FORECAST_ENTITY,
    CONF_PV_POWER_THRESHOLD,
    CONF_SELECT_EMS_MODE,
    CONF_SELECT_INVERTER_MODE,
    CONF_SELL_PRICE_ATTR,
    CONF_SELL_PRICE_ENTITY,
    CONF_SELL_PRICE_MODE,
    CONF_SELL_PRICE_STATIC,
    CONF_SENSOR_BATTERY_POWER,
    CONF_SENSOR_GRID_IMPORT,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_SOC,
    CONF_SOLCAST_D3,
    CONF_SOLCAST_TODAY,
    CONF_SOLCAST_TOMORROW,
    CONF_TARIFF_MODE,
    CONF_WEATHER_ALERT_ENTITY,
    CONF_WINTER_MIN_SOC,
    CONF_EXTERNAL_MIN_SOC_ENTITY,
    DEFAULT_BASE_MIN_SOC,
    DEFAULT_COST_FUNCTION,
    DEFAULT_ENABLE_EEPROM_COUNTER,
    DEFAULT_EMHASS_URL,
    DEFAULT_HORIZON_STEPS,
    DEFAULT_IMPORT_GUARD_DURATION,
    DEFAULT_IMPORT_GUARD_THRESHOLD,
    DEFAULT_PSE_RCE_MULTIPLIER,
    DEFAULT_PV_ENERGY_THRESHOLD,
    DEFAULT_PV_POWER_THRESHOLD,
    DEFAULT_WINTER_MIN_SOC,
    DOMAIN,
    INVERTER_TYPE_DEYE,
    INVERTER_TYPE_GOODWE,
    INVERTER_TYPE_HOYMILES,
    INVERTER_TYPE_SOFAR,
    SELL_PRICE_MODE_PSE_RCE,
    SELL_PRICE_MODE_SENSOR,
    SELL_PRICE_MODE_STATIC,
    TARIFF_MODE_CUSTOM,
    TARIFF_MODE_DYNAMIC,
    TARIFF_MODE_FLAT,
    TARIFF_MODE_G11,
    TARIFF_MODE_G12,
    TARIFF_MODE_G12N,
    TARIFF_MODE_G12R,
    TARIFF_MODE_G12W,
    TARIFF_MODE_G13,
    TARIFF_MODE_G13S,
    TARIFF_MODE_TOU_2ZONE,
    TARIFF_MODE_TOU_WEEKEND,
    TARIFF_MODES,
)


def _safe_float(data: dict[str, Any], key: str, default: float) -> float:
    """Safely parse a float from config dict, preserving 0.0 while handling None/empty values."""
    val = data.get(key)
    if val is None or val == "":
        return float(default)
    try:
        return float(val)
    except (ValueError, TypeError):
        return float(default)


def _safe_int(data: dict[str, Any], key: str, default: int) -> int:
    """Safely parse an int from config dict, preserving 0 while handling None/empty values."""
    val = data.get(key)
    if val is None or val == "":
        return int(default)
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return int(default)


def _build_inverter_actuators_schema_dict(inv_type: str, data: dict[str, Any]) -> dict[Any, Any]:
    """Zbuduj schemat pól wykonawczych dedykowanych dla konkretnego typu inwertera."""
    schema_dict: dict[Any, Any] = {}
    if inv_type == INVERTER_TYPE_GOODWE:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_SELECT_EMS_MODE,
                    description={"suggested_value": data.get(CONF_SELECT_EMS_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_SELECT_INVERTER_MODE,
                    description={"suggested_value": data.get(CONF_SELECT_INVERTER_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_NUMBER_EMS_POWER_LIMIT,
                    description={"suggested_value": data.get(CONF_NUMBER_EMS_POWER_LIMIT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_NUMBER_EXPORT_LIMIT,
                    description={"suggested_value": data.get(CONF_NUMBER_EXPORT_LIMIT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_MIN_EXPORT_LIMIT,
                    description={"suggested_value": data.get(CONF_MIN_EXPORT_LIMIT)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
    elif inv_type == INVERTER_TYPE_DEYE:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_DEYE_SELECT_WORK_MODE,
                    description={"suggested_value": data.get(CONF_DEYE_SELECT_WORK_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_DEYE_SWITCH_GRID_CHARGE,
                    description={"suggested_value": data.get(CONF_DEYE_SWITCH_GRID_CHARGE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain=["switch", "select"])),
                vol.Optional(
                    CONF_DEYE_SWITCH_SELL_SOLAR,
                    description={"suggested_value": data.get(CONF_DEYE_SWITCH_SELL_SOLAR) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="switch")),
                vol.Optional(
                    CONF_DEYE_NUMBER_CHARGE_CURRENT,
                    description={"suggested_value": data.get(CONF_DEYE_NUMBER_CHARGE_CURRENT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
                    description={"suggested_value": data.get(CONF_DEYE_NUMBER_DISCHARGE_CURRENT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
                    description={"suggested_value": data.get(CONF_DEYE_SENSOR_BATTERY_VOLTAGE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
                    default=_safe_float(data, CONF_DEYE_BATTERY_NOMINAL_VOLTAGE, DEFAULT_DEYE_BATTERY_NOMINAL_VOLTAGE),
                ): float,
                vol.Optional(
                    CONF_DEYE_HOLD_MODE,
                    default=str(data.get(CONF_DEYE_HOLD_MODE, DEFAULT_DEYE_HOLD_MODE)),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {
                                "value": DEYE_HOLD_MODE_TOU_SOC,
                                "label": "Time of Use SOC (EPS/LOAD Safe - Recommended)",
                            },
                            {
                                "value": DEYE_HOLD_MODE_DISCHARGE_CURRENT,
                                "label": "Max Discharge Current = 0A (Legacy)",
                            },
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_DEYE_NUMBER_TOU_SOC,
                    description={"suggested_value": data.get(CONF_DEYE_NUMBER_TOU_SOC) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_DEYE_MAX_DISCHARGE_CURRENT,
                    default=_safe_float(data, CONF_DEYE_MAX_DISCHARGE_CURRENT, 0.0),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=500,
                        step=1,
                        unit_of_measurement="A",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(
                    CONF_DEYE_MAX_GRID_CHARGE_CURRENT,
                    default=_safe_float(data, CONF_DEYE_MAX_GRID_CHARGE_CURRENT, 0.0),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=500,
                        step=1,
                        unit_of_measurement="A",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
    elif inv_type == INVERTER_TYPE_HOYMILES:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_HOYMILES_SELECT_EMS_MODE,
                    description={"suggested_value": data.get(CONF_HOYMILES_SELECT_EMS_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
                    description={"suggested_value": data.get(CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
                    description={"suggested_value": data.get(CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
                    description={"suggested_value": data.get(CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
                    description={"suggested_value": data.get(CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
                    description={"suggested_value": data.get(CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_HOYMILES_RATED_POWER,
                    default=_safe_float(data, CONF_HOYMILES_RATED_POWER, DEFAULT_HOYMILES_RATED_POWER),
                ): float,
            }
        )
    elif inv_type == INVERTER_TYPE_SOFAR:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_SOFAR_SELECT_WORK_MODE,
                    description={"suggested_value": data.get(CONF_SOFAR_SELECT_WORK_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_SOFAR_NUMBER_CHARGE_POWER,
                    description={"suggested_value": data.get(CONF_SOFAR_NUMBER_CHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
                    description={"suggested_value": data.get(CONF_SOFAR_NUMBER_DISCHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_SOFAR_BUTTON_COMMIT,
                    description={"suggested_value": data.get(CONF_SOFAR_BUTTON_COMMIT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="button")),
            }
        )
    elif inv_type == INVERTER_TYPE_FOXESS:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_FOXESS_SELECT_WORK_MODE,
                    description={"suggested_value": data.get(CONF_FOXESS_SELECT_WORK_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_MIN_EXPORT_LIMIT,
                    description={"suggested_value": data.get(CONF_MIN_EXPORT_LIMIT)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(
                    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_FOXESS_NUMBER_MIN_SOC,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_MIN_SOC) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT,
                    description={"suggested_value": data.get(CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
            }
        )
    elif inv_type == INVERTER_TYPE_SOLAX:
        schema_dict.update(
            {
                vol.Optional(
                    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
                    description={"suggested_value": data.get(CONF_SOLAX_SELECT_CHARGER_USE_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_SOLAX_SELECT_MANUAL_MODE,
                    description={"suggested_value": data.get(CONF_SOLAX_SELECT_MANUAL_MODE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="select")),
                vol.Optional(
                    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
                    description={"suggested_value": data.get(CONF_SOLAX_NUMBER_CHARGE_CURRENT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
                    description={"suggested_value": data.get(CONF_SOLAX_NUMBER_DISCHARGE_CURRENT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
                vol.Optional(
                    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
                    description={"suggested_value": data.get(CONF_SOLAX_SENSOR_BATTERY_VOLTAGE) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE,
                    default=_safe_float(data, CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE, DEFAULT_SOLAX_BATTERY_NOMINAL_VOLTAGE),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=50.0, max=800.0, step=1.0, unit_of_measurement="V", mode=selector.NumberSelectorMode.BOX
                    )
                ),
            }
        )

    return schema_dict

class SmartStorageConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Smart Storage EMS."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize flow data."""
        self._data: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 1: Podstawowe sensory instalacji i wybór typu inwertera."""
        if user_input is not None:
            self._data.update(user_input)
            if user_input.get(CONF_INVERTER_TYPE) == INVERTER_TYPE_GENERIC:
                return await self.async_step_emhass()
            return await self.async_step_inverter_actuators()

        schema = vol.Schema(
            {
                vol.Required(CONF_INVERTER_TYPE, default=INVERTER_TYPE_GOODWE): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": INVERTER_TYPE_GOODWE, "label": "GoodWe (ET / ES / EH / Lynx)"},
                            {"value": INVERTER_TYPE_DEYE, "label": "Deye / SunSynk / Sol-Ark (sunsynk / ha-solarman)"},
                            {"value": INVERTER_TYPE_SOLAX, "label": "SolaX Power (X1/X3 Gen3 & Gen4 — Beta, solax_modbus)"},
                            {"value": INVERTER_TYPE_SOFAR, "label": "Sofar Solar (HYD — Experimental, solax_modbus only)"},
                            {"value": INVERTER_TYPE_FOXESS, "label": "FoxESS (H1/H3/AIO/KH — Experimental, foxess_modbus)"},
                            {"value": INVERTER_TYPE_HOYMILES, "label": "Hoymiles HIT / HYT (ESPHome Modbus / Hoymiles Cloud)"},
                            {"value": INVERTER_TYPE_GENERIC, "label": "Generic / Custom YAML (Sensors Only — Huawei, Fronius, SMA, Victron...)"},
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(CONF_SENSOR_SOC): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_SENSOR_BATTERY_POWER): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(
                    CONF_INVERT_BATTERY_POWER,
                    default=DEFAULT_INVERT_BATTERY_POWER,
                ): selector.BooleanSelector(),
                vol.Required(CONF_SENSOR_PV_POWER): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Required(CONF_SENSOR_LOAD_POWER): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_SENSOR_GRID_IMPORT): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(
                    CONF_INVERT_GRID_IMPORT,
                    default=DEFAULT_INVERT_GRID_IMPORT,
                ): selector.BooleanSelector(),
                vol.Optional(CONF_BINARY_SENSOR_OFFGRID): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="binary_sensor")
                ),
                vol.Optional(
                    CONF_INVERT_OFFGRID_SENSOR,
                    default=DEFAULT_INVERT_OFFGRID_SENSOR,
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_EEPROM_COUNTER,
                    default=DEFAULT_ENABLE_EEPROM_COUNTER,
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_OBSERVER_ONLY_MODE,
                    default=True,
                ): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_inverter_actuators(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 2: Pola wykonawcze dedykowane WYŁĄCZNIE dla wybranego falownika."""
        errors: dict[str, str] = {}
        inv_type = self._data.get(CONF_INVERTER_TYPE, INVERTER_TYPE_GOODWE)
        if user_input is not None:
            if (
                inv_type == INVERTER_TYPE_DEYE
                and str(user_input.get(CONF_DEYE_HOLD_MODE, DEFAULT_DEYE_HOLD_MODE)) == DEYE_HOLD_MODE_TOU_SOC
                and not user_input.get(CONF_DEYE_NUMBER_TOU_SOC)
            ):
                errors[CONF_DEYE_NUMBER_TOU_SOC] = "deye_tou_soc_required"
                self._data.update(user_input)
            else:
                self._data.update(user_input)
                return await self.async_step_emhass()

        schema_dict = _build_inverter_actuators_schema_dict(inv_type, self._data)
        schema = vol.Schema(schema_dict)
        return self.async_show_form(step_id="inverter_actuators", data_schema=schema, errors=errors)

    async def async_step_emhass(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Step 2: Configure EMHASS connection."""
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_forecasts()

        schema = vol.Schema(
            {
                vol.Required(CONF_EMHASS_URL, default=DEFAULT_EMHASS_URL): str,
                vol.Optional(CONF_EMHASS_TOKEN, default=""): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(CONF_HORIZON_STEPS, default=DEFAULT_HORIZON_STEPS): int,
                vol.Required(CONF_COST_FUNCTION, default=DEFAULT_COST_FUNCTION): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": "auto", "label": "Automatyczny (Zima: cost, Lato: self-consumption, Szpila RCE: profit)"},
                            {"value": "cost", "label": "cost (Minimalizacja kosztów zakupu)"},
                            {"value": "profit", "label": "profit (Maksymalizacja zysku / Arbitraż)"},
                            {"value": "self-consumption", "label": "self-consumption (Autokonsumpcja PV)"},
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(CONF_BATTERY_CAPACITY_KWH): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0.5,
                        max=200.0,
                        step=0.1,
                        unit_of_measurement="kWh",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(CONF_BATTERY_MAX_SOC): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=50,
                        max=100,
                        step=1,
                        unit_of_measurement="%",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(CONF_MAX_CHARGE_POWER_W): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=100,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(CONF_MAX_DISCHARGE_POWER_W): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=100,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="emhass", data_schema=schema)

    async def async_step_forecasts(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Step 3: Configure Forecasts, Tariffs, and Guards."""
        if user_input is not None:
            self._data.update(user_input)
            return self.async_create_entry(title="Smart Storage EMS", data=self._data)

        schema = vol.Schema(
            {
                # --- Grupa 1: Ceny Zakupu Energii (Import / Taryfy) ---
                vol.Required(CONF_TARIFF_MODE, default=TARIFF_MODE_DYNAMIC): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=TARIFF_MODES,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="tariff_mode",
                    )
                ),
                vol.Optional(CONF_G13S_PRICE_PEAK, default=1.25): float,
                vol.Optional(CONF_G13S_PRICE_DAY_OFFPEAK, default=0.55): float,
                vol.Optional(CONF_G13S_PRICE_NIGHT, default=0.60): float,
                vol.Optional(CONF_G13_PRICE_T1, default=0.90): float,
                vol.Optional(CONF_G13_PRICE_T2, default=1.49): float,
                vol.Optional(CONF_G13_PRICE_T3, default=0.62): float,
                vol.Optional(CONF_G12_PRICE_PEAK, default=1.15): float,
                vol.Optional(CONF_G12_PRICE_OFFPEAK, default=0.65): float,
                vol.Optional(CONF_G11_PRICE, default=0.95): float,
                vol.Optional(CONF_BUY_PRICE_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_BUY_PRICE_ATTR, default=""): str,

                # --- Grupa 2: Ceny Sprzedaży Energii / Arbitraż (Eksport) ---
                vol.Required(
                    CONF_SELL_PRICE_MODE,
                    default=SELL_PRICE_MODE_STATIC,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            SELL_PRICE_MODE_STATIC,
                            SELL_PRICE_MODE_SENSOR,
                            SELL_PRICE_MODE_PSE_RCE,
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="sell_price_mode",
                    )
                ),
                vol.Optional(
                    CONF_PSE_RCE_MULTIPLIER,
                    default=DEFAULT_PSE_RCE_MULTIPLIER,
                ): float,
                vol.Optional(CONF_SELL_PRICE_STATIC, default=0.40): float,
                vol.Optional(CONF_SELL_PRICE_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_SELL_PRICE_ATTR, default=""): str,

                # --- Grupa 3: Prognoza Fotowoltaiki (Solcast + Open-Meteo Fallback) ---
                vol.Optional(CONF_SOLCAST_TODAY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_SOLCAST_TOMORROW): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_SOLCAST_D3): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_OPENMETEO_TODAY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_OPENMETEO_TOMORROW): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_OPENMETEO_D3): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_PV_FORECAST_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_PV_FORECAST_ATTR, default="list"): str,
                vol.Optional(CONF_PV_ENERGY_TODAY_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_PV_ENERGY_TOMORROW_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_PV_ENERGY_THRESHOLD, default=DEFAULT_PV_ENERGY_THRESHOLD): float,
                vol.Optional(CONF_PV_POWER_THRESHOLD, default=DEFAULT_PV_POWER_THRESHOLD): float,

                # --- Grupa 4: Prognoza Zużycia Domu (House Load) ---
                vol.Optional(CONF_LOAD_FORECAST_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_LOAD_FORECAST_ATTR, default="list"): str,
                vol.Optional(CONF_LOAD_PROFILE_STATIC, default=""): str,

                # --- Grupa 5: Strażnik Importu i Rezerwy ---
                vol.Optional(CONF_ENABLE_IMPORT_GUARD, default=True): bool,
                vol.Optional(CONF_ENABLE_PRICE_GUARD, default=DEFAULT_ENABLE_PRICE_GUARD): bool,
                vol.Optional(CONF_ALLOW_BATTERY_EXPORT, default=DEFAULT_ALLOW_BATTERY_EXPORT): bool,
                vol.Optional(
                    CONF_IMPORT_GUARD_THRESHOLD,
                    default=DEFAULT_IMPORT_GUARD_THRESHOLD,
                ): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=50,
                            max=5000,
                            step=50,
                            unit_of_measurement="W",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Range(min=50.0, max=5000.0),
                ),
                vol.Optional(
                    CONF_IMPORT_GUARD_DURATION,
                    default=DEFAULT_IMPORT_GUARD_DURATION,
                ): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0,
                            max=300,
                            step=5,
                            unit_of_measurement="s",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Range(min=0, max=300),
                ),
                vol.Optional(CONF_BASE_MIN_SOC, default=DEFAULT_BASE_MIN_SOC): float,
                vol.Optional(CONF_WINTER_MIN_SOC, default=DEFAULT_WINTER_MIN_SOC): float,
                vol.Optional(CONF_EXTERNAL_MIN_SOC_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor", "input_number", "number"])
                ),
                vol.Optional(CONF_OUTSIDE_TEMP_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor", "weather"])
                ),
                vol.Optional(CONF_WEATHER_ALERT_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="binary_sensor")
                ),
            }
        )
        return self.async_show_form(step_id="forecasts", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry) -> config_entries.OptionsFlow:
        """Create options flow handler."""
        return SmartStorageOptionsFlow(config_entry)


INVERTER_STEP_FIELDS = [
    CONF_INVERTER_TYPE,
    CONF_SENSOR_SOC,
    CONF_SENSOR_BATTERY_POWER,
    CONF_INVERT_BATTERY_POWER,
    CONF_SENSOR_PV_POWER,
    CONF_SENSOR_LOAD_POWER,
    CONF_SENSOR_GRID_IMPORT,
    CONF_INVERT_GRID_IMPORT,
    CONF_SELECT_EMS_MODE,
    CONF_SELECT_INVERTER_MODE,
    CONF_NUMBER_EMS_POWER_LIMIT,
    CONF_NUMBER_EXPORT_LIMIT,
    CONF_MIN_EXPORT_LIMIT,
    CONF_BINARY_SENSOR_OFFGRID,
    CONF_INVERT_OFFGRID_SENSOR,
    CONF_ENABLE_EEPROM_COUNTER,
    CONF_OBSERVER_ONLY_MODE,
    CONF_DEYE_SELECT_WORK_MODE,
    CONF_DEYE_SWITCH_GRID_CHARGE,
    CONF_DEYE_SWITCH_SELL_SOLAR,
    CONF_DEYE_NUMBER_CHARGE_CURRENT,
    CONF_DEYE_NUMBER_DISCHARGE_CURRENT,
    CONF_DEYE_SENSOR_BATTERY_VOLTAGE,
    CONF_DEYE_BATTERY_NOMINAL_VOLTAGE,
    CONF_DEYE_HOLD_MODE,
    CONF_DEYE_NUMBER_TOU_SOC,
    CONF_DEYE_MAX_DISCHARGE_CURRENT,
    CONF_DEYE_MAX_GRID_CHARGE_CURRENT,
    CONF_HOYMILES_SELECT_EMS_MODE,
    CONF_HOYMILES_NUMBER_MAX_CHARGE_POWER,
    CONF_HOYMILES_NUMBER_MAX_DISCHARGE_POWER,
    CONF_HOYMILES_NUMBER_FORCE_CHARGE_SOC,
    CONF_HOYMILES_NUMBER_FORCE_DISCHARGE_SOC,
    CONF_HOYMILES_NUMBER_SELF_USE_RESERVE_SOC,
    CONF_HOYMILES_RATED_POWER,
    CONF_SOFAR_SELECT_WORK_MODE,
    CONF_SOFAR_NUMBER_CHARGE_POWER,
    CONF_SOFAR_NUMBER_DISCHARGE_POWER,
    CONF_SOFAR_BUTTON_COMMIT,
    CONF_FOXESS_SELECT_WORK_MODE,
    CONF_FOXESS_NUMBER_FORCE_CHARGE_POWER,
    CONF_FOXESS_NUMBER_FORCE_DISCHARGE_POWER,
    CONF_FOXESS_NUMBER_EXPORT_POWER_LIMIT,
    CONF_FOXESS_NUMBER_MIN_SOC_ON_GRID,
    CONF_FOXESS_NUMBER_MIN_SOC,
    CONF_FOXESS_NUMBER_MAX_CHARGE_CURRENT,
    CONF_SOLAX_SELECT_CHARGER_USE_MODE,
    CONF_SOLAX_SELECT_MANUAL_MODE,
    CONF_SOLAX_NUMBER_CHARGE_CURRENT,
    CONF_SOLAX_NUMBER_DISCHARGE_CURRENT,
    CONF_SOLAX_SENSOR_BATTERY_VOLTAGE,
    CONF_SOLAX_BATTERY_NOMINAL_VOLTAGE,
]

EMHASS_STEP_FIELDS = [
    CONF_EMHASS_URL,
    CONF_EMHASS_TOKEN,
    CONF_HORIZON_STEPS,
    CONF_COST_FUNCTION,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_MAX_SOC,
    CONF_MAX_CHARGE_POWER_W,
    CONF_MAX_DISCHARGE_POWER_W,
]

PRICES_STEP_FIELDS = [
    CONF_TARIFF_MODE,
    CONF_G13S_PRICE_PEAK,
    CONF_G13S_PRICE_DAY_OFFPEAK,
    CONF_G13S_PRICE_NIGHT,
    CONF_G13_PRICE_T1,
    CONF_G13_PRICE_T2,
    CONF_G13_PRICE_T3,
    CONF_G12_PRICE_PEAK,
    CONF_G12_PRICE_OFFPEAK,
    CONF_G11_PRICE,
    CONF_BUY_PRICE_ENTITY,
    CONF_BUY_PRICE_ATTR,
    CONF_SELL_PRICE_MODE,
    CONF_PSE_RCE_MULTIPLIER,
    CONF_SELL_PRICE_STATIC,
    CONF_SELL_PRICE_ENTITY,
    CONF_SELL_PRICE_ATTR,
]

FORECASTS_STEP_FIELDS = [
    CONF_SOLCAST_TODAY,
    CONF_SOLCAST_TOMORROW,
    CONF_SOLCAST_D3,
    CONF_OPENMETEO_TODAY,
    CONF_OPENMETEO_TOMORROW,
    CONF_OPENMETEO_D3,
    CONF_PV_FORECAST_ENTITY,
    CONF_PV_FORECAST_ATTR,
    CONF_PV_ENERGY_TODAY_ENTITY,
    CONF_PV_ENERGY_TOMORROW_ENTITY,
    CONF_PV_ENERGY_THRESHOLD,
    CONF_PV_POWER_THRESHOLD,
    CONF_LOAD_FORECAST_ENTITY,
    CONF_LOAD_FORECAST_ATTR,
    CONF_LOAD_PROFILE_STATIC,
    CONF_SCHEDULE_ENTITY,
    CONF_KEYWORDS_DAY_SHIFT,
    CONF_KEYWORDS_NIGHT_SHIFT,
    CONF_KEYWORDS_OFF_DAY,
    CONF_KEYWORDS_HOME_OFFICE,
]

TARIFFS_STEP_FIELDS = PRICES_STEP_FIELDS + FORECASTS_STEP_FIELDS

GUARDS_STEP_FIELDS = [
    CONF_ENABLE_IMPORT_GUARD,
    CONF_ENABLE_PRICE_GUARD,
    CONF_ALLOW_BATTERY_EXPORT,
    CONF_IMPORT_GUARD_THRESHOLD,
    CONF_IMPORT_GUARD_DURATION,
    CONF_BASE_MIN_SOC,
    CONF_WINTER_MIN_SOC,
    CONF_EXTERNAL_MIN_SOC_ENTITY,
    CONF_OUTSIDE_TEMP_ENTITY,
    CONF_WEATHER_ALERT_ENTITY,
]


class SmartStorageOptionsFlow(config_entries.OptionsFlow):
    """Handle menu-based options flow for full runtime reconfiguration."""

    def __init__(self, config_entry: config_entries.ConfigEntry | None = None) -> None:
        self._entry = config_entry
        self._inverter_data: dict[str, Any] = {}

    @property
    def entry(self) -> config_entries.ConfigEntry:
        """Return the config entry."""
        if self._entry is not None:
            return self._entry
        return self.config_entry

    def _apply_step_updates(self, step_fields: list[str], user_input: dict[str, Any]) -> dict[str, Any]:
        """Update options, ensuring cleared fields overwrite old values with None."""
        new_options = dict(self.entry.options)
        for field in step_fields:
            if field in user_input and user_input[field] not in (None, ""):
                new_options[field] = user_input[field]
            else:
                new_options[field] = None
        return new_options

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Display the main options menu."""
        return self.async_show_menu(
            step_id="init",
            menu_options=["inverter", "emhass", "prices", "forecasts", "guards"],
        )

    async def async_step_inverter(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 1: Podstawowe sensory instalacji i wybór typu falownika."""
        if user_input is not None:
            self._inverter_data = dict(user_input)
            if user_input.get(CONF_INVERTER_TYPE) == INVERTER_TYPE_GENERIC:
                return self.async_create_entry(
                    title="",
                    data=self._apply_step_updates(INVERTER_STEP_FIELDS, self._inverter_data),
                )
            return await self.async_step_inverter_actuators()

        data = {**self.entry.data, **self.entry.options}
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_INVERTER_TYPE,
                    default=data.get(CONF_INVERTER_TYPE, INVERTER_TYPE_GOODWE),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": INVERTER_TYPE_GOODWE, "label": "GoodWe (ET / ES / EH / Lynx)"},
                            {"value": INVERTER_TYPE_DEYE, "label": "Deye / SunSynk / Sol-Ark (sunsynk / ha-solarman)"},
                            {"value": INVERTER_TYPE_SOLAX, "label": "SolaX Power (X1/X3 Gen3 & Gen4 — Beta, solax_modbus)"},
                            {"value": INVERTER_TYPE_SOFAR, "label": "Sofar Solar (HYD — Experimental, solax_modbus only)"},
                            {"value": INVERTER_TYPE_FOXESS, "label": "FoxESS (H1/H3/AIO/KH — Experimental, foxess_modbus)"},
                            {"value": INVERTER_TYPE_HOYMILES, "label": "Hoymiles HIT / HYT (ESPHome Modbus / Hoymiles Cloud)"},
                            {"value": INVERTER_TYPE_GENERIC, "label": "Generic / Custom YAML (Sensors Only — Huawei, Fronius, SMA, Victron...)"},
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(
                    CONF_SENSOR_SOC,
                    default=data.get(CONF_SENSOR_SOC),
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_SENSOR_BATTERY_POWER,
                    description={"suggested_value": data.get(CONF_SENSOR_BATTERY_POWER) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_INVERT_BATTERY_POWER,
                    default=data.get(CONF_INVERT_BATTERY_POWER, DEFAULT_INVERT_BATTERY_POWER),
                ): selector.BooleanSelector(),
                vol.Required(
                    CONF_SENSOR_PV_POWER,
                    default=data.get(CONF_SENSOR_PV_POWER),
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Required(
                    CONF_SENSOR_LOAD_POWER,
                    default=data.get(CONF_SENSOR_LOAD_POWER),
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_SENSOR_GRID_IMPORT,
                    description={"suggested_value": data.get(CONF_SENSOR_GRID_IMPORT) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_INVERT_GRID_IMPORT,
                    default=data.get(CONF_INVERT_GRID_IMPORT, DEFAULT_INVERT_GRID_IMPORT),
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_BINARY_SENSOR_OFFGRID,
                    description={"suggested_value": data.get(CONF_BINARY_SENSOR_OFFGRID) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="binary_sensor")),
                vol.Optional(
                    CONF_INVERT_OFFGRID_SENSOR,
                    default=data.get(CONF_INVERT_OFFGRID_SENSOR, DEFAULT_INVERT_OFFGRID_SENSOR),
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_EEPROM_COUNTER,
                    default=data.get(CONF_ENABLE_EEPROM_COUNTER, DEFAULT_ENABLE_EEPROM_COUNTER),
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_OBSERVER_ONLY_MODE,
                    default=data.get(CONF_OBSERVER_ONLY_MODE, DEFAULT_OBSERVER_ONLY_MODE),
                ): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="inverter", data_schema=schema)

    async def async_step_inverter_actuators(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 2: Regulatory i parametry wykonawcze specyficzne dla wybranego falownika."""
        errors: dict[str, str] = {}
        data = {**self.entry.data, **self.entry.options}
        inv_type = self._inverter_data.get(CONF_INVERTER_TYPE, data.get(CONF_INVERTER_TYPE, INVERTER_TYPE_GOODWE))
        if user_input is not None:
            if (
                inv_type == INVERTER_TYPE_DEYE
                and str(user_input.get(CONF_DEYE_HOLD_MODE, DEFAULT_DEYE_HOLD_MODE)) == DEYE_HOLD_MODE_TOU_SOC
                and not user_input.get(CONF_DEYE_NUMBER_TOU_SOC)
            ):
                errors[CONF_DEYE_NUMBER_TOU_SOC] = "deye_tou_soc_required"
                data = {**data, **user_input}
            else:
                combined = {**self._inverter_data, **user_input}
                return self.async_create_entry(title="", data=self._apply_step_updates(INVERTER_STEP_FIELDS, combined))

        schema_dict = _build_inverter_actuators_schema_dict(inv_type, data)

        schema = vol.Schema(schema_dict)
        return self.async_show_form(step_id="inverter_actuators", data_schema=schema, errors=errors)

    async def async_step_emhass(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Configure EMHASS optimization settings."""
        if user_input is not None:
            return self.async_create_entry(title="", data=self._apply_step_updates(EMHASS_STEP_FIELDS, user_input))

        data = {**self.entry.data, **self.entry.options}
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_EMHASS_URL,
                    default=data.get(CONF_EMHASS_URL, DEFAULT_EMHASS_URL),
                ): str,
                vol.Optional(
                    CONF_EMHASS_TOKEN,
                    description={"suggested_value": data.get(CONF_EMHASS_TOKEN, "")},
                ): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(
                    CONF_HORIZON_STEPS,
                    default=_safe_int(data, CONF_HORIZON_STEPS, DEFAULT_HORIZON_STEPS),
                ): int,
                vol.Required(
                    CONF_COST_FUNCTION,
                    default=data.get(CONF_COST_FUNCTION, DEFAULT_COST_FUNCTION),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": "auto", "label": "Automatyczny (Zima: cost, Lato: self-consumption, Szpila RCE: profit)"},
                            {"value": "cost", "label": "cost (Minimalizacja kosztów zakupu)"},
                            {"value": "profit", "label": "profit (Maksymalizacja zysku / Arbitraż)"},
                            {"value": "self-consumption", "label": "self-consumption (Autokonsumpcja PV)"},
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_BATTERY_CAPACITY_KWH,
                    description={"suggested_value": data.get(CONF_BATTERY_CAPACITY_KWH)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0.5,
                        max=200.0,
                        step=0.1,
                        unit_of_measurement="kWh",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(
                    CONF_BATTERY_MAX_SOC,
                    description={"suggested_value": data.get(CONF_BATTERY_MAX_SOC)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=50,
                        max=100,
                        step=1,
                        unit_of_measurement="%",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(
                    CONF_MAX_CHARGE_POWER_W,
                    description={"suggested_value": data.get(CONF_MAX_CHARGE_POWER_W)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=100,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(
                    CONF_MAX_DISCHARGE_POWER_W,
                    description={"suggested_value": data.get(CONF_MAX_DISCHARGE_POWER_W)},
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=100,
                        max=50000,
                        step=100,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="emhass", data_schema=schema)

    async def async_step_prices(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 1: Wybór modelu taryfy zakupu oraz modelu sprzedaży."""
        if user_input is not None:
            self._tariff_data = dict(user_input)
            return await self.async_step_prices_details()

        data = {**self.entry.data, **self.entry.options}
        schema = vol.Schema(
            {
                # --- Ceny Zakupu Energii (Import / Taryfy) ---
                vol.Required(
                    CONF_TARIFF_MODE,
                    default=data.get(CONF_TARIFF_MODE, TARIFF_MODE_DYNAMIC),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=TARIFF_MODES,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="tariff_mode",
                    )
                ),
                # --- Ceny Sprzedaży Energii / Arbitraż (Eksport) ---
                vol.Required(
                    CONF_SELL_PRICE_MODE,
                    default=data.get(CONF_SELL_PRICE_MODE, SELL_PRICE_MODE_STATIC),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            SELL_PRICE_MODE_STATIC,
                            SELL_PRICE_MODE_SENSOR,
                            SELL_PRICE_MODE_PSE_RCE,
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="sell_price_mode",
                    )
                ),
            }
        )
        return self.async_show_form(step_id="prices", data_schema=schema)

    async def async_step_prices_details(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Krok 2: Szczegółowe stawki cenowe dla wybranej taryfy zakupu i sprzedaży."""
        if user_input is not None:
            combined = {**getattr(self, "_tariff_data", {}), **user_input}
            return self.async_create_entry(title="", data=self._apply_step_updates(PRICES_STEP_FIELDS, combined))

        data = {**self.entry.data, **self.entry.options}
        tariff_mode = getattr(self, "_tariff_data", {}).get(CONF_TARIFF_MODE, data.get(CONF_TARIFF_MODE, TARIFF_MODE_G13S))
        sell_mode = getattr(self, "_tariff_data", {}).get(CONF_SELL_PRICE_MODE, data.get(CONF_SELL_PRICE_MODE, SELL_PRICE_MODE_PSE_RCE))

        schema_dict: dict[Any, Any] = {}

        # 1. Stawki zakupu wg taryfy
        if tariff_mode == TARIFF_MODE_G13S:
            schema_dict.update(
                {
                    vol.Optional(CONF_G13S_PRICE_PEAK, default=_safe_float(data, CONF_G13S_PRICE_PEAK, 1.25)): float,
                    vol.Optional(CONF_G13S_PRICE_DAY_OFFPEAK, default=_safe_float(data, CONF_G13S_PRICE_DAY_OFFPEAK, 0.55)): float,
                    vol.Optional(CONF_G13S_PRICE_NIGHT, default=_safe_float(data, CONF_G13S_PRICE_NIGHT, 0.60)): float,
                }
            )
        elif tariff_mode == TARIFF_MODE_G13:
            schema_dict.update(
                {
                    vol.Optional(CONF_G13_PRICE_T1, default=_safe_float(data, CONF_G13_PRICE_T1, 0.90)): float,
                    vol.Optional(CONF_G13_PRICE_T2, default=_safe_float(data, CONF_G13_PRICE_T2, 1.49)): float,
                    vol.Optional(CONF_G13_PRICE_T3, default=_safe_float(data, CONF_G13_PRICE_T3, 0.62)): float,
                }
            )
        elif tariff_mode in (
            TARIFF_MODE_TOU_2ZONE,
            TARIFF_MODE_TOU_WEEKEND,
            TARIFF_MODE_G12W,
            TARIFF_MODE_G12,
            TARIFF_MODE_G12R,
            TARIFF_MODE_G12N,
        ):
            schema_dict.update(
                {
                    vol.Optional(CONF_G12_PRICE_PEAK, default=_safe_float(data, CONF_G12_PRICE_PEAK, 1.15)): float,
                    vol.Optional(CONF_G12_PRICE_OFFPEAK, default=_safe_float(data, CONF_G12_PRICE_OFFPEAK, 0.65)): float,
                }
            )
        elif tariff_mode in (TARIFF_MODE_FLAT, TARIFF_MODE_G11):
            schema_dict.update(
                {
                    vol.Optional(CONF_G11_PRICE, default=_safe_float(data, CONF_G11_PRICE, 0.95)): float,
                }
            )
        elif tariff_mode in (TARIFF_MODE_DYNAMIC, TARIFF_MODE_CUSTOM):
            schema_dict.update(
                {
                    vol.Optional(
                        CONF_BUY_PRICE_ENTITY,
                        description={"suggested_value": data.get(CONF_BUY_PRICE_ENTITY) or None},
                    ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                    vol.Optional(
                        CONF_BUY_PRICE_ATTR,
                        default=data.get(CONF_BUY_PRICE_ATTR, ""),
                    ): str,
                }
            )

        # 2. Parametry sprzedaży wg sell_mode
        if sell_mode == SELL_PRICE_MODE_PSE_RCE:
            schema_dict.update(
                {
                    vol.Optional(
                        CONF_PSE_RCE_MULTIPLIER,
                        default=_safe_float(data, CONF_PSE_RCE_MULTIPLIER, DEFAULT_PSE_RCE_MULTIPLIER),
                    ): float,
                }
            )
        elif sell_mode == SELL_PRICE_MODE_STATIC:
            schema_dict.update(
                {
                    vol.Optional(
                        CONF_SELL_PRICE_STATIC,
                        default=_safe_float(data, CONF_SELL_PRICE_STATIC, 0.40),
                    ): float,
                }
            )
        elif sell_mode == SELL_PRICE_MODE_SENSOR:
            schema_dict.update(
                {
                    vol.Optional(
                        CONF_SELL_PRICE_ENTITY,
                        description={"suggested_value": data.get(CONF_SELL_PRICE_ENTITY) or None},
                    ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                    vol.Optional(
                        CONF_SELL_PRICE_ATTR,
                        default=data.get(CONF_SELL_PRICE_ATTR, ""),
                    ): str,
                }
            )

        schema = vol.Schema(schema_dict)
        return self.async_show_form(step_id="prices_details", data_schema=schema)

    async def async_step_forecasts(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Configure Forecast sources (PV & House Load)."""
        if user_input is not None:
            return self.async_create_entry(title="", data=self._apply_step_updates(FORECASTS_STEP_FIELDS, user_input))

        data = {**self.entry.data, **self.entry.options}
        schema = vol.Schema(
            {
                # --- Prognoza Fotowoltaiki (Solcast + Open-Meteo Fallback) ---
                vol.Optional(
                    CONF_SOLCAST_TODAY,
                    description={"suggested_value": data.get(CONF_SOLCAST_TODAY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_SOLCAST_TOMORROW,
                    description={"suggested_value": data.get(CONF_SOLCAST_TOMORROW) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_SOLCAST_D3,
                    description={"suggested_value": data.get(CONF_SOLCAST_D3) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_OPENMETEO_TODAY,
                    description={"suggested_value": data.get(CONF_OPENMETEO_TODAY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_OPENMETEO_TOMORROW,
                    description={"suggested_value": data.get(CONF_OPENMETEO_TOMORROW) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_OPENMETEO_D3,
                    description={"suggested_value": data.get(CONF_OPENMETEO_D3) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_PV_FORECAST_ENTITY,
                    description={"suggested_value": data.get(CONF_PV_FORECAST_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_PV_FORECAST_ATTR,
                    default=data.get(CONF_PV_FORECAST_ATTR, "list"),
                ): str,
                vol.Optional(
                    CONF_PV_ENERGY_TODAY_ENTITY,
                    description={"suggested_value": data.get(CONF_PV_ENERGY_TODAY_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_PV_ENERGY_TOMORROW_ENTITY,
                    description={"suggested_value": data.get(CONF_PV_ENERGY_TOMORROW_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_PV_ENERGY_THRESHOLD,
                    default=_safe_float(data, CONF_PV_ENERGY_THRESHOLD, DEFAULT_PV_ENERGY_THRESHOLD),
                ): float,
                vol.Optional(
                    CONF_PV_POWER_THRESHOLD,
                    default=_safe_float(data, CONF_PV_POWER_THRESHOLD, DEFAULT_PV_POWER_THRESHOLD),
                ): float,

                # --- Prognoza Zużycia Domu (House Load) ---
                vol.Optional(
                    CONF_LOAD_FORECAST_ENTITY,
                    description={"suggested_value": data.get(CONF_LOAD_FORECAST_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Optional(
                    CONF_LOAD_FORECAST_ATTR,
                    default=data.get(CONF_LOAD_FORECAST_ATTR, "list"),
                ): str,
                vol.Optional(
                    CONF_LOAD_PROFILE_STATIC,
                    default=str(data.get(CONF_LOAD_PROFILE_STATIC) or ""),
                ): str,

                # --- Harmonogram, Zmianowość & Home Office ---
                vol.Optional(
                    CONF_SCHEDULE_ENTITY,
                    description={"suggested_value": data.get(CONF_SCHEDULE_ENTITY) or None},
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["calendar", "sensor", "input_select", "input_boolean"])
                ),
                vol.Optional(
                    CONF_KEYWORDS_DAY_SHIFT,
                    default=str(data.get(CONF_KEYWORDS_DAY_SHIFT, DEFAULT_KEYWORDS_DAY_SHIFT)),
                ): str,
                vol.Optional(
                    CONF_KEYWORDS_NIGHT_SHIFT,
                    default=str(data.get(CONF_KEYWORDS_NIGHT_SHIFT, DEFAULT_KEYWORDS_NIGHT_SHIFT)),
                ): str,
                vol.Optional(
                    CONF_KEYWORDS_OFF_DAY,
                    default=str(data.get(CONF_KEYWORDS_OFF_DAY, DEFAULT_KEYWORDS_OFF_DAY)),
                ): str,
                vol.Optional(
                    CONF_KEYWORDS_HOME_OFFICE,
                    default=str(data.get(CONF_KEYWORDS_HOME_OFFICE, DEFAULT_KEYWORDS_HOME_OFFICE)),
                ): str,
            }
        )
        return self.async_show_form(step_id="forecasts", data_schema=schema)

    async def async_step_guards(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Configure Guards and Reserves."""
        if user_input is not None:
            return self.async_create_entry(title="", data=self._apply_step_updates(GUARDS_STEP_FIELDS, user_input))

        data = {**self.entry.data, **self.entry.options}
        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_ENABLE_IMPORT_GUARD,
                    default=bool(data.get(CONF_ENABLE_IMPORT_GUARD, True)),
                ): bool,
                vol.Optional(
                    CONF_ENABLE_PRICE_GUARD,
                    default=bool(data.get(CONF_ENABLE_PRICE_GUARD, DEFAULT_ENABLE_PRICE_GUARD)),
                ): bool,
                vol.Optional(
                    CONF_ALLOW_BATTERY_EXPORT,
                    default=bool(data.get(CONF_ALLOW_BATTERY_EXPORT, DEFAULT_ALLOW_BATTERY_EXPORT)),
                ): bool,
                vol.Optional(
                    CONF_IMPORT_GUARD_THRESHOLD,
                    default=_safe_float(data, CONF_IMPORT_GUARD_THRESHOLD, DEFAULT_IMPORT_GUARD_THRESHOLD),
                ): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=50,
                            max=5000,
                            step=50,
                            unit_of_measurement="W",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Range(min=50.0, max=5000.0),
                ),
                vol.Optional(
                    CONF_IMPORT_GUARD_DURATION,
                    default=_safe_int(data, CONF_IMPORT_GUARD_DURATION, DEFAULT_IMPORT_GUARD_DURATION),
                ): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0,
                            max=300,
                            step=5,
                            unit_of_measurement="s",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Range(min=0, max=300),
                ),
                vol.Optional(
                    CONF_BASE_MIN_SOC,
                    default=_safe_float(data, CONF_BASE_MIN_SOC, DEFAULT_BASE_MIN_SOC),
                ): float,
                vol.Optional(
                    CONF_WINTER_MIN_SOC,
                    default=_safe_float(data, CONF_WINTER_MIN_SOC, DEFAULT_WINTER_MIN_SOC),
                ): float,
                vol.Optional(
                    CONF_EXTERNAL_MIN_SOC_ENTITY,
                    description={"suggested_value": data.get(CONF_EXTERNAL_MIN_SOC_ENTITY) or None},
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor", "input_number", "number"])
                ),
                vol.Optional(
                    CONF_OUTSIDE_TEMP_ENTITY,
                    description={"suggested_value": data.get(CONF_OUTSIDE_TEMP_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor", "weather"])),
                vol.Optional(
                    CONF_WEATHER_ALERT_ENTITY,
                    description={"suggested_value": data.get(CONF_WEATHER_ALERT_ENTITY) or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="binary_sensor")),
            }
        )
        return self.async_show_form(step_id="guards", data_schema=schema)

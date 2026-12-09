# SolaX, FoxESS, Hoymiles & Sofar Home Assistant Battery EMS

Native inverter drivers for **SolaX, FoxESS, Hoymiles, Sofar**, and **Generic YAML** hybrid inverters in Home Assistant, connecting **EMHASS** optimization directly to real-time battery control.

## Why Use Native Drivers Instead of Custom Automations?

Controlling a hybrid inverter from EMHASS forecasts via ad-hoc automations usually breaks on edge cases: inverter mode flapping, excessive Modbus/Flash writes, or grid import spikes during peak hours. **Smart Storage EMS** provides a unified execution layer with:

- **Native inverter drivers**: Built-in support for **GoodWe**, **Deye** (ToU / SOC Hold), **SolaX**, **FoxESS**, **Hoymiles**, **Sofar**, plus a **Generic Inverter** adapter for any other brand exposed in Home Assistant.
- **EEPROM / Flash write minimization**: Only writes to inverter control entities when the target mode or power changes beyond a configurable deadband.
- **Import Guard**: Monitors real-time grid import and overrides standby when a sudden load occurs during expensive hours.
- **48-hour forecast & Lovelace cards**: Built-in cards showing battery SoC trajectory, planned charge/discharge, tariff prices, and live inverter actions.

## Supported Inverter Drivers

| Brand | Control Method | Documentation |
|---|---|---|
| **GoodWe** | Native driver (`eco_charge`, `self_use`/`general`, `eco_discharge` standby) | [GoodWe EMS Guide](goodwe-home-assistant-ems.md) |
| **Deye** | Native driver (ToU slots, SOC Hold, readback verification) | [Deye Setup Guide](INVERTER_DEYE_SETUP_EN.md) |
| **SolaX** | Native driver (work mode + charge/discharge power control) | Configured via UI Config Flow |
| **FoxESS** | Native driver (work mode + power limits in Watts) | Configured via UI Config Flow |
| **Hoymiles** | Native driver (power/percent conversion, hold, force charge) | Configured via UI Config Flow |
| **Sofar** | Native driver (hold, self-use, force charge/export in Watts) | Configured via UI Config Flow |
| **Any other brand** | Generic Inverter YAML / template entity adapter | [Generic Inverter Guide](HOWTO_GENERIC_INVERTER_YAML_EN.md) |

## Quick Installation

1. Install **Smart Storage EMS** from **Home Assistant Marketplace** (`Settings → Marketplace`).
2. Ensure **EMHASS** is running ([EMHASS Installation Guide](HOWTO_INSTALL_EMHASS.md)).
3. Add **Smart Storage EMS** in `Settings → Devices & Services`, pick your inverter brand, and map your sensors.
4. Need help matching entities? Use the [AI Setup Assistant](AI_SETUP_ASSISTANT.md).

## Related Documentation

- [Comparison of Home Assistant EMS Solutions](COMPARISON_EMS_SOLUTIONS_EN.md)
- [Dynamic Tariffs (Tibber, Nord Pool, RCE) Guide](dynamic-tariffs-tibber-nordpool-rce.md)
- [Technical FAQ](faq-ems-home-assistant.md)
- Repository: [ha-smart-storage-ems](https://github.com/jannowakk/ha-smart-storage-ems)

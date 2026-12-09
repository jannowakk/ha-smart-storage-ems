# GoodWe Hybrid Inverter + Home Assistant EMS & Dynamic Tariffs

Automatic battery energy management for **GoodWe ET, EH, BT, and SBP** hybrid inverters in Home Assistant using **EMHASS** (Model Predictive Control) without writing custom YAML automations.

## What Problem Does This Solve?

The official Home Assistant GoodWe integration exposes inverter modes and power limits, while **EMHASS** calculates an optimal 48-hour battery schedule. However, connecting the two reliably requires handling:

- **Flash/EEPROM wear protection**: Writing inverter registers every minute degrades non-volatile memory. Smart Storage EMS applies deadbands, readback verification, and state-change filtering so registers are only written when the strategy actually changes.
- **Peak-zone Import Guard**: If a sudden high load (induction cooktop, heat pump, EV) pulls power from the grid during an expensive tariff window, Import Guard reacts in seconds and switches to self-consumption.
- **Dynamic Min SoC & Reserve Protection**: Automatically raises the minimum battery reserve before frost or storms and prevents unnecessary deep discharge.
- **GoodWe mode compatibility**: Supports `self_use` as well as fallback to `general` mode on models where `self_use` is unavailable (e.g., GW6K-ETA-G20).

## Supported GoodWe Workflows

| Scenario | Behavior |
|---|---|
| Cheap tariff window (grid charging) | Sets GoodWe eco-charge / force-charge power according to the EMHASS plan |
| Cheap tariff window (no charging needed) | Holds battery in standby (`eco_discharge` / `0 W`) so cheap grid power covers house load and battery stays full for peak hours |
| Expensive peak window | Switches to `self_use` (or `general`) to cover house load from the battery |
| High PV surplus + high sell price | Exports PV surplus while preserving battery state |
| Sudden grid import spike in peak | Import Guard overrides standby and restores self-consumption |

## Quick Installation

1. Install **Smart Storage EMS** from **Home Assistant Marketplace** (`Settings → Marketplace`).
2. Install and run the **EMHASS** add-on (see [HOWTO_INSTALL_EMHASS.md](HOWTO_INSTALL_EMHASS.md)).
3. Add the integration in Home Assistant (`Settings → Devices & Services → Add Integration → Smart Storage EMS`), select **GoodWe**, and map your existing GoodWe entities (Battery SoC, House Consumption, Grid Power, PV Power).
4. Optional: use the [AI Setup Assistant](AI_SETUP_ASSISTANT.md) to verify your entity mapping in minutes.

## Related Documentation

- [Comparison of Home Assistant EMS Solutions](COMPARISON_EMS_SOLUTIONS_EN.md)
- [Dynamic Tariffs (Tibber, Nord Pool, RCE) & ToU Guide](dynamic-tariffs-tibber-nordpool-rce.md)
- [Technical FAQ](faq-ems-home-assistant.md)
- Repository: [ha-smart-storage-ems](https://github.com/jannowakk/ha-smart-storage-ems)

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
| **FoxESS** | Native driver (work mode + auto W/kW force charge/discharge & export limit) | See FoxESS section below |
| **Hoymiles** | Native driver (power/percent conversion, hold, force charge) | Configured via UI Config Flow |
| **Sofar** | Native driver (hold, self-use, force charge/export in Watts) | Configured via UI Config Flow |
| **Any other brand** | Generic Inverter YAML / template entity adapter | [Generic Inverter Guide](HOWTO_GENERIC_INVERTER_YAML_EN.md) |

## Quick Installation

1. Install **Smart Storage EMS** from **Home Assistant Marketplace** (`Settings → Marketplace`).
2. Ensure **EMHASS** is running ([EMHASS Installation Guide](HOWTO_INSTALL_EMHASS.md)).
3. Add **Smart Storage EMS** in `Settings → Devices & Services`, pick your inverter brand, and map your sensors.
4. Need help matching entities? Use the [AI Setup Assistant](AI_SETUP_ASSISTANT.md).

## Sofar Solar HYD (G3 / `solax_modbus`) Entity Mapping & Optional Solarman V5 Proxy

### Recommended Entity Mapping (`wills106/homeassistant-solax-modbus`)

| Smart Storage EMS Field | Typical `solax_modbus` Entity | Notes |
|---|---|---|
| **Grid Import Sensor** | `sensor.*_active_power_pcc_total` | Sofar reports grid import as negative — enable **Invert Grid Import sensor sign** (`invert_grid_import`) |
| **Work Mode (`select`)** | `select.*_energy_storage_mode` | Driver switches between `Self Use` and `Passive Mode` |
| **Charge Power (`number`)** | `number.*_passive_maximum_battery_power` | Upper bound of Passive Mode `[min, max]` window |
| **Discharge Power (`number`)** | `number.*_passive_minimum_battery_power` | Lower bound of Passive Mode `[min, max]` window (auto-detected negative/bidirectional range) |
| **Commit Button (`button`)** | `button.*_passive_update_battery_charge_discharge` | Required for `solax_modbus` G3; sends the Passive Mode setpoint frame on change (never map `*timeout*` buttons here — EEPROM protection) |

Important one-time setup for Sofar G3 (`solax_modbus`):
- **Disable `Passive: Timeout` once before running EMS:** in Home Assistant set `select.*_passive_timeout` to **`Disabled`** and press **`button.*_passive_update_timeout` once**. Simply changing the dropdown does not write to the inverter until the update button is pressed. If a finite timeout (e.g., `5 Hours`) with `Force Standby` remains active, long `Passive Mode` Hold windows will expire into `Force Standby`, causing subsequent grid-charge commands to drop back to `0 W` after ~60 s (if already stuck, switch `Energy Storage Mode` to `Self Use` → `Passive Mode` once after saving `Disabled`).

### Optional: Using `solax_modbus` Over Factory Solarman Stick (LSW-3) Without RS485

A physical **RS485-to-ETH/USB** adapter is still the most reliable connection. However, if you want to run `solax_modbus` over the factory Solarman Wi-Fi stick **without switching the logger to transparent mode** (keeping the Solarman cloud working), you can run a local Modbus TCP → Solarman V5 bridge via **Pyscript** (`/config/pyscript/solarman_proxy.py` + `pysolarmanv5` in `/config/pyscript/requirements.txt`) and point `solax_modbus` to `127.0.0.1:1502`:

```python
import asyncio
from pysolarmanv5 import PySolarmanV5Async

# Replace with your local logger IP and serial number
LOGGER_IP = "192.168.1.50"
LOGGER_SERIAL = 1234567890
LOGGER_PORT = 8899
LOCAL_PORT = 1502
SLAVE_ID = 1

solarman = None
server = None
lock = asyncio.Lock()


async def _ensure_connected():
    global solarman
    if solarman is None:
        solarman = PySolarmanV5Async(
            LOGGER_IP,
            LOGGER_SERIAL,
            port=LOGGER_PORT,
            mb_slave_id=SLAVE_ID,
            auto_reconnect=True,
            socket_timeout=10,
            v5_error_correction=True,
        )
        await solarman.connect()
        log.info("Solarman V5 Proxy: connected to logger.")


async def _reset_logger():
    global solarman
    if solarman is not None:
        try:
            await solarman.disconnect()
        except Exception:
            pass
        solarman = None


async def handle_client(reader, writer):
    try:
        while True:
            # Read 6-byte Modbus TCP MBAP header, then exact PDU length
            header = await reader.readexactly(6)
            pdu_len = int.from_bytes(header[4:6], "big")
            if pdu_len <= 0 or pdu_len > 260:
                break
            frame = header + await reader.readexactly(pdu_len)
            async with lock:
                try:
                    await _ensure_connected()
                    response = await solarman.send_raw_modbus_frame(frame)
                except Exception as exc:
                    log.warning(f"Solarman Proxy reconnect [{type(exc).__name__}]")
                    await _reset_logger()
                    break
            if response:
                writer.write(response)
                await writer.drain()
    except asyncio.IncompleteReadError:
        pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass


@time_trigger("startup")
async def start_proxy():
    global server
    try:
        server = await asyncio.start_server(handle_client, "127.0.0.1", LOCAL_PORT)
        log.info(f"Solarman V5 Proxy listening on 127.0.0.1:{LOCAL_PORT}")
        async with lock:
            await _ensure_connected()
    except Exception as exc:
        log.error(f"Solarman Proxy startup error [{type(exc).__name__}]: {exc!r}")


@time_trigger("shutdown")
async def stop_proxy():
    global server
    if server is not None:
        server.close()
        try:
            await server.wait_closed()
        except Exception:
            pass
        server = None
    async with lock:
        await _reset_logger()
```

## FoxESS H1 / H3 / H3 Smart (`nathanmarlor/foxess_modbus`) Entity Mapping

For FoxESS hybrid inverters integrated locally via [`nathanmarlor/foxess_modbus`](https://github.com/nathanmarlor/foxess_modbus):

| Smart Storage EMS Field | Typical `foxess_modbus` Entity | Notes |
|---|---|---|
| **Work Mode (`select`)** | `select.*_work_mode` | Supports `Self Use`, `Feed-in First`, `Back-up`, `Force Charge`, `Force Discharge` (falls back automatically to `Back-up`/`Feed-in First` on models/firmwares without dedicated Force options) |
| **Force Charge Power (`number`)** | `number.*_force_charge_power` | Unit (`kW` or `W`) and `min`/`max`/`step` bounds are auto-detected |
| **Force Discharge Power (`number`)** | `number.*_force_discharge_power` | Optional; enables controlled `Force Discharge` arbitrage (auto `kW`/`W`) |
| **Export Power Limit (`number`)** | `number.*_export_power_limit` | Optional; used with **Minimum Target Export Limit** (typically in `W`) |
| **Battery Power Sensor** | `sensor.*_inverter_battery_power` | Positive = discharge (leave **Invert Battery Power** unchecked) |
| **Grid Import Sensor** | `sensor.*_grid_ct` (or `sensor.*_grid_consumption`) | `Grid CT` reports import as negative — enable **Invert Grid Import** (not needed for positive-only `Grid Consumption`) |

Important notes for FoxESS H3 Smart:
- **Disable Mode Scheduler in the FoxESS app** before leaving Observer (Dry-Run) mode so the inverter's built-in schedule does not override local Modbus commands.
- **Sensor units (`kW` vs `W`):** `foxess_modbus` exposes power sensors (`PV Power`, `Load Power`, `Inverter Battery Power`, `Grid CT` / `Grid Consumption`) in `kW`. Both power sensors and control entities (`force_charge_power`, `force_discharge_power`, `export_power_limit`) automatically detect and scale `kW` and `W` — no YAML template sensors required.

## Related Documentation

- [Comparison of Home Assistant EMS Solutions](COMPARISON_EMS_SOLUTIONS_EN.md)
- [Dynamic Tariffs (Tibber, Nord Pool, RCE) Guide](dynamic-tariffs-tibber-nordpool-rce.md)
- [Technical FAQ](faq-ems-home-assistant.md)
- Repository: [ha-smart-storage-ems](https://github.com/jannowakk/ha-smart-storage-ems)

# Dynamic Tariffs (Tibber, Nord Pool, EPEX, RCE) & Battery Arbitrage in Home Assistant

Automate home battery charging and discharging against **hourly dynamic electricity prices** and **multi-zone Time-of-Use (ToU) tariffs** in Home Assistant using **Smart Storage EMS** + **EMHASS**.

## Supported Tariff Models

- **Dynamic hourly/15-min tariffs**: Works with any Home Assistant price sensor exposing today/tomorrow price arrays — including **Nord Pool**, **Tibber**, **ENTSO-E**, **EPEX Spot**, and Polish **RCE (PSE)** market prices.
- **Multi-zone Time-of-Use (ToU) tariffs**: Built-in schedules for **G12**, **G12w**, **G12r**, **G12n**, **G13**, **G13s** (with automatic Polish public holiday detection) and flat **G11**.
- **Separate buy & sell prices**: Full support for asymmetric buy/sell pricing (grid distribution fees + market sell price), preventing unprofitable cycling.

## Real-World Economics, Not Naive Arbitrage

Naive battery scripts charge whenever the price dips by a few cents and end up losing money once conversion losses and battery wear are counted. Smart Storage EMS accounts for:

- **Round-trip AC/DC conversion efficiency** (typically 85–90%).
- **Battery cycle degradation cost** so the system only charges from the grid when the price spread actually pays off.
- **PV forecast integration**: Supports custom PV sensors, **Solcast**, and **Open-Meteo** (15-min slot aggregation) so the battery leaves room for free solar generation.
- **Price Guard**: Blocks accidental grid charging during expensive peak windows even if a forecast glitches.

Read the real-world invoice analysis: [Dynamic Tariffs vs G13 Benchmark](CASE_STUDY_TARIFF_BENCHMARK_G13_VS_DYNAMIC_EN.md).

## Quick Installation

1. Install **Smart Storage EMS** from **Home Assistant Marketplace** (`Settings → Marketplace`).
2. Configure your tariff mode or point to your dynamic price sensor (Nord Pool / Tibber / RCE) in the UI Config Flow.
3. Connect **EMHASS** ([EMHASS Setup Guide](HOWTO_INSTALL_EMHASS.md)) and let the 30-minute rolling MPC loop manage your inverter automatically.

## Related Documentation

- [GoodWe Hybrid Inverter Guide](goodwe-home-assistant-ems.md)
- [Deye Hybrid Inverter Guide](INVERTER_DEYE_SETUP_EN.md)
- [SolaX, FoxESS, Hoymiles & Sofar Guide](solax-foxess-hoymiles-ems.md)
- [Technical FAQ](faq-ems-home-assistant.md)
- Repository: [ha-smart-storage-ems](https://github.com/jannowakk/ha-smart-storage-ems)

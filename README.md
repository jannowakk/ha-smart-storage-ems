<p align="center">
  <img src="docs/images/icon.png" width="140" alt="Smart Storage EMS Logo" />
</p>

# Smart Storage EMS 🔋⚡

<p align="center">
  <strong>🇬🇧 English</strong> &nbsp;|&nbsp; <a href="README.pl.md">🇵🇱 Polski (Wersja polska)</a>
</p>

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=jannowakk&repository=ha-smart-storage-ems&category=integration)
[![Home Assistant Marketplace](https://img.shields.io/badge/Home_Assistant-Marketplace-41BDF5.svg)](https://github.com/hacs/default)
[![GitHub Release](https://img.shields.io/github/v/release/jannowakk/ha-smart-storage-ems?color=blue&logo=github)](https://github.com/jannowakk/ha-smart-storage-ems/releases)
[![GitHub Stars](https://img.shields.io/github/stars/jannowakk/ha-smart-storage-ems?style=social)](https://github.com/jannowakk/ha-smart-storage-ems/stargazers)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPLv3-blue.svg)](LICENSE)
[![Facebook Group](https://img.shields.io/badge/Facebook_Group-Smart_Storage_EMS-1877F2?style=flat&logo=facebook&logoColor=white)](https://www.facebook.com/groups/smartstorageems)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/jannowakk)

**Smart Storage EMS** is an intelligent, autonomous Energy Management System for Home Assistant that translates mathematical optimization plans (EMHASS MPC/MILP) into safe, hardware-level physical control of hybrid solar inverters.

Designed from the ground up to completely eliminate the need to maintain hundreds of lines of fragile Jinja2 templates, complex YAML automations, and manual `rest_command` calls. Supports multiple hybrid inverters out-of-the-box via an extensible Hardware Abstraction Layer (HAL).

> [!NOTE]
> **Project Status:** This integration is under active, rapid development. While it runs reliably and safely in real-world production setups (including GoodWe ET/ES + EMHASS), please do not expect a turnkey out-of-the-box solution for every arbitrary hardware setup yet. Feedback, testing, and contributions are very welcome!

💬 **Community & Support:** Join our Facebook Group **[Smart Storage EMS – Home Assistant](https://www.facebook.com/groups/smartstorageems)** (setup help, inverter tests, dashboards & tariff discussions).

<p align="center">
  <a href="https://www.facebook.com/groups/smartstorageems">
    <img src="docs/images/fb_group_banner.jpg" width="720" alt="Smart Storage EMS – Facebook Group" />
  </a>
</p>

---

## 📑 Table of Contents

* [💡 Design Philosophy: Balanced Home EMS Over Blind Arbitrage](#-design-philosophy-balanced-home-ems-over-blind-arbitrage)
* [🌟 Key Features](#-key-features)
* [🏗️ Architecture](#-architecture)
* [📦 Installation](#-installation)
  * [💻 Install Home Assistant OS on Windows VirtualBox (Step-by-Step Guide) ➔](docs/HOWTO_INSTALL_HAOS_WINDOWS.md)
  * [🧠 Install & Configure EMHASS Optimization Engine (Step-by-Step Guide) ➔](docs/HOWTO_INSTALL_EMHASS.md)
  * [🤖 Interactive AI Setup Assistant (Tailored Guide for Your Inverter & Tariff, PL) ➔](docs/AI_SETUP_ASSISTANT.md)
  * [🧪 How to Install BETA / Pre-release Versions in Marketplace ➔](docs/HOWTO_INSTALL_BETA_EN.md)
  * [👴 Simple Beginner-Friendly Deye Setup Guide ➔](docs/INVERTER_DEYE_BEGINNER_GUIDE_EN.md)
  * [🔧 Custom Inverter Control in YAML (Generic Mode — Huawei, Fronius, SMA, Victron...) ➔](docs/HOWTO_GENERIC_INVERTER_YAML_EN.md)
  * [⚡ GoodWe Hybrid Inverter EMS & Dynamic Tariffs Guide ➔](docs/goodwe-home-assistant-ems.md)
  * [🔌 SolaX, FoxESS, Hoymiles & Sofar EMS Guide ➔](docs/solax-foxess-hoymiles-ems.md)
  * [💶 Dynamic Tariffs (Tibber, Nord Pool, EPEX, RCE) & Battery Arbitrage Guide ➔](docs/dynamic-tariffs-tibber-nordpool-rce.md)
  * [❓ Technical FAQ (Home Assistant & EMHASS) ➔](docs/faq-ems-home-assistant.md)
  * [⚖️ Comparison: Smart Storage EMS vs Predbat vs EMHASS vs HAEO vs PowerSync vs Commercial EMS ➔](docs/COMPARISON_EMS_SOLUTIONS_EN.md)
* [🚀 Quick Start](#-quick-start)
* [⚙️ Exposed Entities](#-exposed-entities)
* [📊 Built-In Lovelace Dashboard Cards](#-built-in-lovelace-dashboard-cards)
* [🔍 Troubleshooting & Native Diagnostics](#-troubleshooting--native-diagnostics)
* [📖 Detailed Configuration Guide](#-detailed-configuration-guide)
* [❓ FAQ: Control Logic & EMS Strategy](#-faq-control-logic--ems-strategy)
* [🗺️ Roadmap](#-roadmap)
* [📚 Real-World Case Studies](#-real-world-case-studies)
* [☕ Support the Project](#-support-the-project)
* [📄 License & Disclaimer](#-license--disclaimer)

---

## 💡 Design Philosophy: Balanced Home EMS Over Blind Arbitrage

When building this integration, the goal was to strike the **sweet spot between three pillars**:
1. **Home Energy Resilience** (grid outage backup buffer, reserving energy for heat pump operation during winter freezes).
2. **Battery Cell Longevity** (avoiding excessive micro-cycling during cheap off-peak tariffs and unnecessary high-C thermal wear).
3. **Genuine Electricity Bill Reduction** (leveraging off-peak tariff valleys, dynamic market prices, and surplus solar PV).

This system was engineered from the perspective of a **real single-family homeowner with a heat pump and a family**, not a speculative virtual power plant.

If you are looking for pure, aggressive energy-trading profit maximization regardless of battery degradation or blackout reserve risk, the conservative default thresholds may feel cautious.

However, the architecture is completely flexible:
* Through the **Options Flow** UI (*Configure*), you can lower the baseline `Min SoC` down to your battery's DoD floor (e.g. `10–15%`), switch the EMHASS cost function to `profit`, raise export power limits, and disable weather reserves—**effortlessly shifting the system from conservative protection toward aggressive grid arbitrage**.

---

## 🌟 Key Features

* **100% UI-Driven Setup (Config & Options Flow):** Select inverter entities, EMHASS settings, forecasts, and tariffs directly in Home Assistant without writing a single line of YAML.
* **Modular Inverter HAL (Hardware Abstraction Layer):** Register-safe, native hardware drivers for GoodWe, Deye / SunSynk, Hoymiles, FoxESS, and Sofar Solar.
* **Zero Import Guard (Real-Time Protection):** Eliminates inverter response lag. If house import exceeds a configured safety threshold (e.g. `> 300 W`) while the battery has available charge above Min SoC, the Guard immediately enforces native self-consumption in sub-second time.
* **Zero-Wear Inverter Protection:** Dynamic deadband and hysteresis algorithms protect the inverter's Flash/EEPROM memory from wear caused by excessive write cycles. Includes an optional persistent writes counter.
* **Off-Peak Battery Protection (Standby Mode):** During cheap tariff windows, the battery enters `battery_standby` so the house draws inexpensive grid power directly instead of burning battery cycles.
* **Dynamic Min SoC Buffer:** Automatically raises minimum battery reserve during winter months (Oct–Mar) based on outdoor temperature (frost factor) and active weather alerts (blackout protection).
* **Off-Grid Safety Lock:** Immediately freezes all EMS write commands to the inverter during grid outages / islanding mode, preserving EPS/Backup stability.
* **Built-In Forecasting & Tariff Engine:** Native 48h rolling PV generation (Solcast + Open-Meteo fallback), built-in parametric daily house load profiling (zero-load fallback), built-in Polish multi-zone tariffs (G13s, G13, G12w, G12, G12r, G12n, G11), and direct PSE RCE dynamic market price fetching.
* **Built-In Autodiagnostics:** Native HA diagnostics download (with automatic secret redaction) plus interactive Lovelace Autodiagnostics and 24h Visual Timeline cards.

---

### 🔌 Supported Hybrid Inverters (Hardware Matrix)

| Inverter Brand | Supported Series / Models | Driver Status | Supported Operating Modes |
| :--- | :--- | :---: | :--- |
| **GoodWe** | ET, ES, EH, BH, BT series | 🟢 **Stable (Field-Tested)** | Auto/Self-Use, Standby, Charge, Discharge, Export |
| **Deye / SunSynk** | SUN-SG01/03/04/05, 3-Phase LP3/HP3 | 🟡 **Beta** ([📖 Setup Guide](docs/INVERTER_DEYE_SETUP_EN.md)) | Zero-Export, Selling First, TOU Charge/Sell, Current Limits |
| **Hoymiles** | HYS / HYT Hybrid Series | 🟡 **Beta** | Self-Consumption, TOU, Peak Shaving |
| **FoxESS** | H1, H3, AC1, AIO Series | 🟡 **Beta** | Self-Use, Feed-in, Force Charge |
| **Sofar Solar** | HYD 3K–20K Series | 🟡 **Beta** | Self-Use, Time-of-Use, Standby |
| **SolaX Power** | X1/X3-Hybrid Gen3 & Gen4, Qcells Q.VOLT | 🟡 **Beta** | Self-Use, Back Up (Standby), Feedin Priority, Manual Charge |
| **Victron Energy** | MultiPlus-II / ESS | 🔵 *Roadmap* | Modbus-TCP / Venus OS HAL |
| **Huawei** | SUN2000 + LUNA2000 | 🔵 *Roadmap* | Remote TOU via Modbus |

---

### 💡 Why Smart Storage EMS?

Building an efficient home battery automation usually requires choosing between complex, hard-to-maintain YAML scripts and opaque external systems. **Smart Storage EMS** bridges this gap as a native, 100% local Home Assistant integration:

* **100% UI Configuration (Zero YAML):** Set up your inverter mapping, battery limits, tariffs, and optimization profiles entirely through native Config Flow and Options Flow menus.
* **Universal Inverter Entity HAL:** Standardizes control across GoodWe, Deye/SunSynk, Hoymiles, FoxESS, and Sofar Solar by mapping to your existing Home Assistant inverter integration entities.
* **Sub-Second Zero-Import Guard:** While predictive hourly models calculate general dispatch schedules, the local real-time Guard eliminates inverter control lag and cuts grid draw instantly when sudden home loads turn on.
* **Native Polish Market Tariffs:** Out-of-the-box support for multi-zone tariffs (G13, G13s, G12w, G12, G12r, G12n, G11), dynamic PSE RCE market pricing, and official Polish public holiday calendar rules.
* **Heating & Building Dynamics Aware:** Protects your home during winter freezes with temperature-dependent dynamic Min SoC curves, ensuring battery reserves for heat pumps and essential backup circuits.
* **Hardware EEPROM / Flash Protection:** Intelligent deadbands and command tracking prevent excessive flash memory wear on your inverter from high-frequency register writes.

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────┐
│               1. DATA INPUTS (UI FLOW)                 │
│  [Inverter Entities]  [Tariffs & RCE]   [PV Forecasts] │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│         2. COORDINATOR & EMHASS CLIENT (Python)        │
│  • Automatic 48h (96-step) "from-now" slicing          │
│  • Clock-aligned EMHASS MPC run every 30 min           │
│  • Translates P_batt_forecast & P_grid_forecast        │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│         3. ZERO IMPORT GUARD (REAL-TIME)               │
│  • Subscribes directly to grid import sensor events    │
│  • Reacts instantly when import exceeds safety limit   │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│         4. INVERTER DRIVER (INVERTER HAL)              │
│  • Writes safe register modes (GoodWe / extensible)    │
└────────────────────────────────────────────────────────┘
```

---

## 📦 Installation

### Method 1: ⚡ 1-Click Install (Fastest – via My Home Assistant)
Click the badge below to open your Home Assistant instance and add this repository to HACS automatically:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=jannowakk&repository=ha-smart-storage-ems&category=integration)

1. Click **Add**, then **Download**.
2. **Restart Home Assistant**.
3. Go to **Settings -> Devices & Services -> Add Integration** and search for **Smart Storage EMS**.

---

### Method 2: Home Assistant Marketplace (Official Store)
Since **Smart Storage EMS** is included in the official **Home Assistant Marketplace**:
1. Open **Settings → Marketplace** in Home Assistant.
2. Search for **Smart Storage EMS**.
3. Click **Download**, then **Restart Home Assistant**.
4. Go to **Settings -> Devices & Services -> Add Integration** and search for **Smart Storage EMS**.

---

### Method 3: Manual Installation (Without Marketplace)
1. Download the latest release ZIP from the [Releases](https://github.com/jannowakk/ha-smart-storage-ems/releases) page.
2. Copy `custom_components/smart_storage_ems` into your Home Assistant `/config/custom_components/` directory.
3. **Restart Home Assistant** and add the integration via **Settings -> Devices & Services**.

---

## 🚀 Quick Start

**Prerequisites:** Before setting up the integration, ensure that you have installed and running the official **EMHASS** add-on ([📖 see step-by-step setup guide](docs/HOWTO_INSTALL_EMHASS.md)), which serves as the required mathematical optimization engine for Smart Storage EMS.

> [!IMPORTANT]
> **Two Most Critical Setup Rules (Common Beginner Pitfalls):**
> 1. **Grid Import Power Sensor:** Select strictly an **instantaneous active power sensor in Watts [W]** (e.g. `400 W`, positive value when drawing power from the grid), **NEVER a total energy meter in [kWh]**! Passing an energy sensor will cause the Zero Import Guard to believe the household is drawing huge megawatts and lock down normal operation.
> 2. **Tariff & Energy Prices:** In 95% of setups, **leave the custom price entity fields EMPTY**. Selecting `g12w`, `g13`, `g11` or `pse_rce` means the integration automatically generates tariffs, holidays, and live PSE market rates. Custom entity fields are strictly for advanced setups and require a continuous rolling 48h (96-step) **"from now"** vector ([see how it is calculated below](#-what-does-a-48h-from-now-vector-mean-and-how-is-it-computed)).

Navigate to **Settings -> Devices & Services -> Add Integration -> Smart Storage EMS**. The setup wizard has 3 steps:

### 1. Inverter & Battery
Map the entities provided by your inverter integration (GoodWe, Deye, Hoymiles, Sofar, or FoxESS):

* **Battery SoC:** e.g. `sensor.goodwe_battery_state_of_charge` *(%)*
* **PV Power:** e.g. `sensor.goodwe_pv_power` *(W)*
* **House Consumption:** e.g. `sensor.goodwe_house_consumption` *(W)*
* **Grid Import Power:** e.g. `sensor.goodwe_active_power` or `sensor.grid_import_power` *(**Important:** Instantaneous active power in Watts [W], positive when importing from grid – **NOT energy in kWh!** Required for Zero Import Guard)*
* **Battery Power:** e.g. `sensor.goodwe_battery_power` *(W)*
* **Inverter Control Actuators (Step 2 of wizard):** Work modes and power limits tailored to your inverter model. *(Tip: To test the system in read-only Observer Mode first without touching your inverter, leave the actuator fields empty).*

### 2. EMHASS Connection
* **URL:** `http://localhost:5000` (port `5000` for EMHASS; `localhost` is automatically normalized to `127.0.0.1` to prevent IPv6 Docker issues).
* **API Token:** Required on EMHASS v0.18.10+ (leave blank for older versions).
* **Horizon:** `96` (48 hours in 30-minute intervals).
* **Cost Function:** `auto` (sunny surplus >14 kWh $\rightarrow$ `self-consumption`, price spike $\rightarrow$ `profit`, cloudy/winter $\rightarrow$ `cost`).
* 📖 *Step-by-step illustrated setup guide:* [🧠 EMHASS Add-on Setup & Configuration Guide](docs/HOWTO_INSTALL_EMHASS.md)

### 3. Forecasts & Tariffs
* **Buy Tariff:** Choose a built-in Polish TOU/flat tariff (`g13s`, `g13`, `g12w`, `g12`, `g12r`, `g12n`, `g11`) – **leave custom price entity blank!** Or choose `custom` to supply your own 48h dynamic price sensor.
* **Sell Price Mode:** `pse_rce` (built-in official PSE API client – **leave custom price entity blank!**), `sensor`, or `static`.
* **PV Forecast:** Select your 3 standard Solcast sensors (Today, Tomorrow, Day 3) — the integration automatically stitches and slices the 48h "from-now" vector.
* **House Load Forecast:** **Leave blank** to use the built-in zero-config parametric daily load template anchored to real-time house load, or supply your own 48h sensor.

---

## ⚙️ Exposed Entities

Once configured, the integration creates the following entities:

* `sensor.smart_storage_ems_status`: Current active EMS state (e.g. `Autokonsumpcja (Auto)`, `Ładowanie z sieci`, `Standby`).
* `sensor.smart_storage_ems_zalecana_akcja`: Stable, language-independent `enum` sensor (`self_consumption`, `hold_standby`, `force_charge`, `export_pv`, `force_discharge`) with `reason_code` and `target_power_w` attributes—designed for custom YAML inverter control ([guide](docs/HOWTO_GENERIC_INVERTER_YAML_EN.md)).
* `sensor.smart_storage_ems_moc_zadana`: Target battery power setpoint in Watts.
* `sensor.smart_storage_ems_dynamiczny_min_soc`: Real-time calculated dynamic Min SoC (`%`).
* `sensor.smart_storage_ems_tryb_sezonowy`: Active thermodynamic mode (`lato` / `zima`).
* `sensor.smart_storage_ems_prognoza_pv_48h`: Generated 48h (96-step) rolling PV power forecast vector sent to EMHASS.
* `sensor.smart_storage_ems_prognoza_zuzycia_domu_48h`: Generated 48h (96-step) rolling house load forecast vector sent to EMHASS.
* `sensor.smart_storage_ems_diagnostyka` *(Diagnostic category)*: System health summary, entity checks, inverter readback, and recent EMS decision history.
* `select.smart_storage_ems_tryb_pracy`: Operation mode selector (`auto_mpc`, `hold_standby`, `force_charge`, `self_use`). Switching back to `auto_mpc` triggers an immediate MPC re-optimization.
* `switch.smart_storage_ems_straznik_importu`: Enable/disable Zero Import Guard.
* `switch.smart_storage_ems_rezerwa_burzowa`: Enable/disable weather/storm reserve boost.
* `switch.smart_storage_ems_praca_zdalna_home_office`: Manual override switch to force the Home Office load archetype for the current day.
* `binary_sensor.smart_storage_ems_tania_strefa_taryfowa`: Smart Home trigger (`on` during cheap off-peak tariff valleys — ideal for EV chargers, boilers, or dishwashers).
* `binary_sensor.smart_storage_ems_nadwyzka_pv_dom_i_magazyn_zabezpieczone`: Smart Home trigger (`on` when PV surplus exceeds house load and the battery is full or charging at max power — ideal for Power-to-Heat / DHW diversion).
* `button.smart_storage_ems_przelicz_mpc_teraz`: Button to immediately trigger an EMHASS MPC run.

---

## 📊 Built-In Lovelace Dashboard Cards

The integration automatically registers **four self-contained frontend cards** (100% vanilla Web Components—zero external frontend dependencies required). All cards are **fully bilingual (English & Polish)** and automatically follow your Home Assistant interface language:

### 1. Control Card & Interactive 48h MPC Chart

| Control Card (`custom:smart-storage-card`) | 48h MPC Plan Chart (`custom:smart-storage-chart-card`) |
| :---: | :---: |
| ![Smart Storage EMS Control Card](docs/images/smart-storage-card.png) | ![48h MPC Optimization Chart](docs/images/smart-storage-chart-card.png) |

* **Control Card (`custom:smart-storage-card`):** Live SoC bar with dynamic reserve marker, real-time power flows, **Decision Economics bar** (live buy/RCE prices, upcoming valley & peak + plain-language reason for the current action), Zero Import Guard status, and quick mode controls.
* **48h MPC Chart (`custom:smart-storage-chart-card`):** Dual-axis HTML5 Canvas chart plotting planned battery charge/discharge power, projected SoC curve, PV forecast, house load, tariff zones, **Plan Timeline (Daily Plan)** with plain-language phase explanations, plan health summary pills (peak import, min SoC, PV utilization), and KPI summary tiles with interactive legend toggles.

### 2. Autodiagnostics Card (New in v1.3.0!)

| Tab: Sensors & Inverter | Tab: 48h Vectors & Solver |
| :---: | :---: |
| ![Autodiagnostics - Sensors & Inverter](docs/images/smart-storage-diagnostic-card-health.png) | ![Autodiagnostics - Vectors & Solver](docs/images/smart-storage-diagnostic-card-vectors.png) |

* **Autodiagnostics Card (`custom:smart-storage-diagnostic-card`):** Complete health-check control center organized into 3 tabs:
  * **Sensors & Inverter:** Automatic availability checks, unit-mismatch alerts (catching `kW` vs `W` scaling traps), 48h vector length/sample verification, and live inverter entity readback from Home Assistant.
  * **48h Vectors & Solver:** Min/avg/max summary statistics for house load, buy tariff, PV forecast, and sell price curves, plus full EMHASS HTTP error reporting.
  * **Decisions & Logs:** Recent EMS decision log with engineering reasons, alongside an in-memory RAM log terminal (`INFO`, `WARNING`, `ERROR`)—zero SQLite bloat.
  * **1-Click JSON Export:** *JSON Report* button generates and downloads a sanitized diagnostic bundle directly in the browser.

### 3. Energy Balance & Cost Card (New in v1.8.0!)

<p align="center">
  <img src="docs/images/smart-storage-ledger-card.jpg" width="420" alt="Smart Storage EMS Energy Balance Card" />
</p>

* **Energy Balance Card (`custom:smart-storage-ledger-card`):** Real-world financial ledger built from metered power flows with **1h hourly netting**:
  * **Daily & Monthly Net Cost:** Actual grid import cost minus export revenue (excluding fixed grid fees), persisted across Home Assistant restarts.
  * **Tariff Efficiency:** Weighted average purchase price per kWh compared against the flat tariff average, plus the percentage share of grid imports occurring in cheap off-peak zones.
  * **Battery Utilization & Data Quality:** Equivalent full battery cycles (EFC) for the month and data completeness indicator.

Example dashboard YAML configuration:

```yaml
type: vertical-stack
cards:
  - type: custom:smart-storage-card
    title: Smart Storage EMS
  - type: custom:smart-storage-chart-card
    title: "Smart Storage EMS: 48h MPC Optimization Plan"
    horizon_hours: 48
  - type: custom:smart-storage-ledger-card
  - type: custom:smart-storage-diagnostic-card
    title: "Smart Storage EMS: Autodiagnostics"
```

---

## 🔍 Troubleshooting & Native Diagnostics

In addition to the Lovelace card, the integration implements Home Assistant's native Diagnostics platform:
* Navigate to **Settings -> Devices & Services -> Smart Storage EMS**.
* Open the three-dot menu (`⋮`) and select **Download diagnostics**.
* Home Assistant generates a sanitized JSON snapshot on the fly (API tokens and keys are automatically masked as `***REDACTED***`), containing environment versions, entity states/units, decision history, and the exact 96-step vectors sent to EMHASS—ready to attach to GitHub issues.

---

## 📖 Detailed Configuration Guide

---

### 🕒 What Does a 48h "From-Now" Vector Mean and How Is It Computed?

Most external integrations in Home Assistant (such as Nord Pool for energy rates or standard PV energy sensors) publish data **for full calendar days starting from midnight (`00:00 – 23:59`)** or split values across separate attributes (`today` and `tomorrow`).

The EMHASS mathematical optimizer operates on a **rolling horizon (MPC – Model Predictive Control)**. It does not optimize the past starting from `00:00`; instead, it computes the global cost optimum for the **upcoming 48 hours starting exactly from the current 30-minute clock slot (step 0)**.

#### Practical Calculation Example:
Suppose the current time is **14:15**:
1. The current active time slot (step `0`) is **`14:00 – 14:30`**.
2. A single 24-hour day consists of 48 half-hour slots (24h × 2).
3. By 14:00, 28 slots of today have already elapsed (14h × 2 = 28 slots).
4. Remaining in today: 48 – 28 = **20 slots** (from 14:00 to 23:30).
5. The entire next day (day D+1): **48 slots** (from 00:00 to 23:30).
6. The day after tomorrow (day D+2) to complete the 96-step horizon: 96 – (20 + 48) = **28 slots** (from 00:00 to 14:00).

Therefore, the "from now" vector sent to the solver must be a continuous list of exactly 96 numbers:
```text
[20 values from today 14:00] + [48 values from tomorrow] + [28 values from day after 00:00-14:00] = 96 elements
```

#### Why You Do NOT Need to Construct This Manually in 95% of Cases:
**Smart Storage EMS** was specifically designed to eliminate fragile Jinja2 templates:
* **For buy tariffs:** Selecting `g12w`, `g13`, `g13s`, or `g11` automatically generates the 96-step rolling vector based on clock and Polish calendar rules.
* **For sell prices:** Selecting `pse_rce` fetches official Polish PSE market rates and aggregates them into the 96-step rolling vector automatically.
* **For solar PV:** Simply provide your 3 standard Solcast sensors (Today, Tomorrow, Day 3)—the integration stitches and slices the "from-now" vector automatically.
* **For house consumption:** Leave empty—the integration applies an adaptive parametric household profile anchored to live building load.

**When should you provide a custom sensor?**
Only if you subscribe to an external dynamic tariff broker or run your own specialized forecasting model that already publishes a 96-step list attribute starting from the current slot.

---

### Step 1: Inverter & Battery

| Field | Required | Expected Unit / Format | Notes & Common Pitfalls |
| :--- | :---: | :--- | :--- |
| **Inverter Type** | Yes | `goodwe`, `deye`, `hoymiles`, `sofar`, `foxess` | Hardware Abstraction Layer (HAL) driver. |
| **Battery SoC Sensor** | Yes | `%` (`0–100`) | Current battery charge level, e.g. `sensor.goodwe_battery_state_of_charge`. |
| **Battery Power Sensor** | No | `W` (Watts) | Instantaneous charge/discharge power (used for UI card visualization). |
| **Current PV Power Sensor** | Yes | `W` (Watts) | Live solar production. Injected as `pv_now` (step 0) and evaluated by the solar-day threshold. |
| **House Consumption Sensor** | Yes | `W` (Watts) | Current building load. Injected as `load_now` (step 0) and used to compute dynamic export power. |
| **Grid Import Power Sensor** | No | `W` (Watts, active power) | Instantaneous grid import power in **Watts [W]** (**positive** during import, e.g. `sensor.goodwe_active_power` or `sensor.grid_import_power`). **Required for Zero Import Guard.** <br>⚠️ **Common Pitfall:** Do NOT select an energy meter in [kWh]! The guard requires active power [W]. |
| **EMS Mode Select** | Yes | `select.*` | Inverter EMS mode entity, e.g. `select.goodwe_ems_mode`. |
| **Inverter Mode Select** | Yes | `select.*` | General operation mode entity (used to return to native self-consumption). |
| **EMS Power Limit Number** | No | `number.*` (`W`) | Controls charge/export target wattage. Without it, forced charge/export cannot set power limits. |
| **Grid Export Limit Number** | No | `number.*` (`W`) | Ensures export limit does not remain throttled below `10000 W` when grid-tied. |
| **Off-Grid Binary Sensor** | No | `binary_sensor.*` | When `on` (grid loss / islanding), all inverter writes are strictly frozen to protect EPS/Backup power. |

---

### Step 2: EMHASS Connection

| Field | Required | Default | Description & Tips |
| :--- | :---: | :--- | :--- |
| **EMHASS Server URL** | Yes | `http://localhost:5000` | URL of your EMHASS server/add-on (port **5000**, not HA's 8123). Automatically maps `localhost` $\rightarrow$ `127.0.0.1` for Docker reliability. |
| **EMHASS API Token** | Optional* | *(empty)* | **Required for EMHASS v0.18.10+ (including v0.18.11+).** Enter the exact `emhass_api_token` string configured in your EMHASS add-on. Leave empty for older EMHASS versions. |
| **Prediction Horizon** | Yes | `96` | Number of 30-minute optimization steps (`96` = **48 hours**). |
| **Cost Function** | Yes | `auto` | `auto` (dynamically switches between `self-consumption`, `profit`, and `cost`) or explicit `cost` / `profit` / `self-consumption`. |

> [!IMPORTANT]
> **Required Pre-Configuration Inside EMHASS:**
> Before running optimizations, verify your EMHASS add-on configuration (`config_emhass.yaml` or Add-on UI) includes your physical hardware limits:
> * **`set_use_battery: true`** (defaults to `false` in stock EMHASS!).
> * **`optimization_time_step: 30`** (matches the 96-step 48h horizon).
> * **`battery_nominal_energy_capacity`** in Watt-hours (Wh), e.g. `10000` for a 10 kWh battery.
> * **`battery_maximum_charge_power` & `battery_maximum_discharge_power`** in Watts (W), e.g. `5000` or `8000`.
> * **`maximum_power_from_grid` & `maximum_power_to_grid`** set to the **lower** of your grid connection contract power or inverter nominal rating (e.g. `10000` W).

---

### Step 3: Tariffs, Forecasts & Safety Guards

* **Tariff Modes (`g13s` / `g13` / `g12w` / `g12` / `g12r` / `g12n` / `g11` / `custom`):**
  * Built-in rolling generators for Polish multi-zone tariffs (including statutory fixed and movable holidays), or `custom` to read your own dynamic price list sensor (`buy_price_entity` + `buy_price_attr`).
* **Sell Price Modes (`sell_price_mode`):**
  * `pse_rce` *(default)*: Fetches official 15-minute RCE prices directly from PSE S.A. (`api.raporty.pse.pl`), aggregates to 30-min steps, and applies an optional multiplier (e.g. `1.23` for VAT).
  * `sensor` or `static`.
* **Solar PV Forecasts:** Solcast (Today / Tomorrow / Day 3 `detailedForecast`), automatic Open-Meteo fallback, or custom 48h vector (`pv_forecast_entity`).
* **Zero Import Guard & Dynamic Reserves:**
  * `base_min_soc` & `winter_min_soc` use decimal fractions (e.g. `0.20` = `20%` for houses without heat pumps, `0.50` = `50%` for heat pump reserves). `winter_min_soc` acts as the configurable winter reserve baseline, scaled by the frost factor (+15% at $-20^\circ\text{C}$) and severe weather alerts.
  * `outside_temp_entity` accepts any temperature sensor or `weather.*` entity to linearly scale winter Min SoC (`40%` at $0^\circ\text{C}$ up to `55%` at $-20^\circ\text{C}$).
  * `weather_alert_entity` raises reserve minimums (`>= 30%` summer, `>= 35%` winter) during severe weather alerts.

---

## ❓ FAQ: Control Logic & EMS Strategy

> [!NOTE]
> **Reference Installation:**  
> Algorithms were developed and field-tested on a live installation: **GoodWe ET hybrid inverter + GoodWe Lynx D HV battery (10 kWh)** operating on a 3-zone TOU tariff + **dynamic PSE RCE**, heat pump, and **EMHASS**. All thresholds are configurable via Options Flow.

1. **Why a hybrid control model between the inverter and EMHASS?**
   Continuous external `discharge_battery` commands suffer from network latency and throttle export. Instead, the inverter's native `self_use` + `auto` handles millisecond household load spikes, while EMS (`general`) takes over only for planned grid charging, off-peak `battery_standby`, and scheduled RCE export.
2. **Why does the system sometimes block battery discharging during off-peak hours?**
   Because of Round-Trip Efficiency ($\sim 81\%$) and cell stress cost. Discharging energy stored at `0.62 PLN/kWh` actually costs `~0.815 PLN/kWh`—burning battery charge when grid import costs `0.62 PLN/kWh` loses money and wastes valuable evening peak capacity. See the full mathematical breakdown in **[docs/CASE_STUDY_SOLVER_DECISIONS_EN.md](docs/CASE_STUDY_SOLVER_DECISIONS_EN.md)**.
3. **How is mode flapping prevented around Min SoC?**
   Winter Min SoC adapts dynamically to temperature, PV forecast, and weather warnings, protected by hysteresis: `auto` disables only when `SoC <= min_soc + 5%` (held for ≥ 30 s) and re-enables only after recharging to `SoC >= min_soc + 7%`. See the winter heat pump case study in **[docs/CASE_STUDY_MIN_SOC_HEAT_PUMP_EN.md](docs/CASE_STUDY_MIN_SOC_HEAT_PUMP_EN.md)**.
4. **How are Winter (`zima`) and Summer (`lato`) regimes switched?**
   Using solar thresholds (default `14 kWh` / `1000 W` PV): during heating season (Oct–Mar), nights stay in winter protection mode and switch to daytime self-consumption only once real PV exceeds `1000 W` (with cloud-bounce filtering).
5. **How is Off-Grid / EPS backup protected?**
   Whenever `binary_sensor_offgrid` turns `on`, all inverter register writes are blocked. Once grid power returns, EMS waits 5 seconds for voltage/frequency stabilization before restoring normal operation.

---

## 🗺️ Roadmap

- [x] MVP: EMHASS Long-MPC + GoodWe ET/ES Inverter HAL.
- [x] Real-time Zero Import Guard.
- [x] Dynamic Min SoC (Winter regime + Frost factor + Storm alerts).
- [x] Built-in Polish tariffs module (G13s, G13, G12w, G12, G12r, G12n, G11 with holiday calendar).
- [x] Custom Lovelace cards for real-time control and 48h MPC plan visualization.
- [x] Native zero-YAML forecast engine (Solcast + Open-Meteo fallback + built-in daily load template).
- [x] Direct PSE S.A. dynamic RCE price integration (`api.raporty.pse.pl`).
- [x] EMHASS Bearer Token support (`v0.18.10+` / `v0.18.11+`).
- [x] Built-in Autodiagnostics Lovelace card (`custom:smart-storage-diagnostic-card`) & HA native diagnostics.
- [x] Inverter HAL expansion: SolaX Power (X1/X3-Hybrid Gen3/Gen4), FoxESS (H1/H3/AIO), Deye (SunSynk/Sol-Ark), Hoymiles (HIT-G3), and Sofar Solar (HYD) support.
- [x] Shift-work & Home Office calendar integration: Google/iCal 4-archetype engine (`biuro`, `home_office`, `weekend_wolne`, `nocka`) with regex word-boundary keyword filtering, manual Home Office override switch, and HVAC/heat pump automation hooks (`sensor.smart_storage_ems_aktywny_archetyp_grafiku`, `binary_sensor.smart_storage_ems_domownik_obecny_w_ciagu_dnia`).
- [x] Passive Load Observer (P85): background 85th percentile load calculation directly from HA recorder history (dual workday vs weekend curves).
- [x] Persistent Inverter EEPROM/Flash writes counter surviving Home Assistant restarts (`SmartStorageEepromWritesSensor`).
- [x] Smart Home helper binary sensors: Cheap Tariff Active, PV Surplus Over Battery & Load (Power-to-Heat / DHW diversion / EV hooks).
- [x] Decision Economics bar on the Control Card & ImportGuard 2.0 (anti-flapping debounce & economic breakeven gate).
- [x] Unified Home Assistant Service Device (`DeviceInfo` with automatic migration) & single hardware-level Observer Mode write gate across all inverter drivers.
- [ ] 📋 Grid Phase & Current Guard: dynamic per-phase current limiter preventing main breaker trips during EV charging and heat pump cycles.
- [ ] 📋 PGE G12e flexible solar tariff support (month-dependent solar off-peak windows).
- [ ] 📋 Intuitive `-1 / 0 / +1` EMHASS tuning sliders (Charge/Discharge bias, arbitrage vs cell protection, SoC buffer stiffness).
- [ ] 📋 Additional inverter HAL drivers: Victron MultiPlus-II / ESS, Huawei LUNA.

---

## 📚 Real-World Case Studies

In-depth technical and economic breakdowns documenting actual operational telemetry from live installations:

* **[Case Study: Why Did the Optimizer Avoid Discharging in the Cheap Valley?](docs/CASE_STUDY_SOLVER_DECISIONS_EN.md)**  
  Mathematical breakdown of 81% round-trip efficiency, cell stress costs, and why draining the battery during cheap off-peak rates generates a financial loss over a 48h horizon.
* **[Case Study: Dynamic Min SoC Protection During Winter Heat Pump Peak](docs/CASE_STUDY_MIN_SOC_HEAT_PUMP_EN.md)**  
  High-drain (~3.8 kW) cold weather behavior, how the inverter halts discharge at 40% Min SoC, and how EMHASS sizes afternoon charging to 89% to match evening peak demand without grid stress.
* **[Case Study: 3,546-Hour Multi-Tariff Benchmark (G11 vs G12 vs G12w vs G13 vs Dynamic RCE)](docs/CASE_STUDY_TARIFF_BENCHMARK_G13_VS_DYNAMIC_EN.md)**  
  Empirical comparison of major Polish electricity tariffs across 3,546 actual hours in a home with a heat pump and battery storage: why G13 saves ~50% on purchase costs (0.64 PLN/kWh), why flat G11 still beats dynamic pricing, and why wholesale Day-Ahead dynamic pricing (Pstryk) is an expensive trap in winter (+99% cost).
* **[Case Study: 120 m² House Without a Battery & Storage ROI Analysis (5–20 kWh)](docs/CASE_STUDY_NO_BATTERY_AND_ROI_EN.md)**  
  Tariff comparison for a heat-pump home without storage (why G12w wins without a battery while G13 becomes a trap), paired with a 4-tier capacity & payback (ROI) breakdown for 5, 10, 15, and 20 kWh LFP storage.

---

## ☕ Support the Project

If **Smart Storage EMS** has helped optimize your home battery, reduced your electricity bills, or protected your inverter from wear, consider supporting ongoing development:

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/jannowakk)

---

## 📄 License & Trademark Policy

Distributed under the **[GNU AGPL v3](LICENSE)** license ([informational Polish summary](LICENSE_PL.md)).  
Please review our **[Trademark & Brand Policy](TRADEMARK.md)** regarding commercial use of the project name and visual assets.

> [!WARNING]
> **Disclaimer (Use at Your Own Risk):**
> This software is provided **"AS IS"**, without warranty of any kind, express or implied (pursuant to Sections 15 and 16 of the GNU AGPL v3). This integration writes operational commands directly to inverter hardware and battery storage. The author assumes no liability for hardware damage, system faults, energy loss, or financial loss resulting from installing, configuring, or using this software. You use this project entirely at your own risk.

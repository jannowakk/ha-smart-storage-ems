# Comparison of Energy Management Systems (EMS / HEMS) — Open-Source & Commercial (EU / PL)

<p align="center">
  <a href="COMPARISON_EMS_SOLUTIONS.md">🇵🇱 Polski</a> &nbsp;|&nbsp; <strong>🇬🇧 English</strong>
</p>

A comprehensive, technical benchmark of EMS/HEMS solutions for battery storage management and dynamic tariff cost optimization (multi-zone tariffs and spot prices like PSE RCE / EPEX).

This document focuses **strictly on engineering facts** (architecture, solver engines, flash memory wear, heat pump coordination, pricing models, and real constraints—including the limitations of **Smart Storage EMS** itself) to assist users in making an informed decision.

---

## 1. Open-Source Solutions in the Home Assistant Ecosystem

| Feature | **Smart Storage EMS** | **Predbat** (`batpred`) | **Raw EMHASS** | **HAEO** (`hass-energy/haeo`) | **PowerSync** (`bolagnaise/PowerSync`) | **Akkudoktor EOS** | **Deye Energy Manager** (`pasierbrg`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **License / Cost** | **Open-Source (AGPL v3), free** | Open-Source, free | Open-Source (MIT), free | Open-Source, free | Open-Source (HACS) + optional cloud ($4.99/mo) / GitHub Sponsors | Open-Source, free | Open-Source (MIT), free |
| **Project Link** | [GitHub Repo](https://github.com/jannowakk/ha-smart-storage-ems) | [GitHub Repo](https://github.com/springfall2008/batpred) | [EMHASS Docs](https://emhass.readthedocs.io/) | [GitHub Repo](https://github.com/hass-energy/haeo) | [GitHub Repo](https://github.com/bolagnaise/PowerSync) | [GitHub Repo](https://github.com/Akkudoktor-EOS/EOS) | [GitHub Repo](https://github.com/pasierbrg/deye-energy-manager) |
| **Architecture** | Native HACS integration + stateless **EMHASS** add-on | Dedicated HA Add-on (or legacy AppDaemon) | Standalone HA Add-on or Docker container | Native HACS integration (no Docker add-on) | Native HACS integration (built-in solver) | Standalone backend server + community HA bridges | Native HACS integration (pure Python, no external add-on) |
| **Optimization Engine** | **MILP / LP (48h MPC)** via EMHASS | Custom Python simulation / cost heuristic | LP / MILP (48h MPC) | Graph-based Linear Programming (LP) | Built-in LP solver (`powersync-optimiser`) | Genetic / predictive algorithm | Local deterministic 48h heuristic / simulator (`Optimizer Core`) + optional advisory AI |
| **Configuration** | **100% UI (`Config Flow`)** | `apps.yaml` file + helper entities | Web UI / config files + custom YAML/Jinja2 in HA | HA UI (energy network graph) | HA UI (`Config Flow`) | Backend config + HA bridge setup | HA UI (`Config Flow`) + card controls |
| **Direct Inverter Control** | **Yes** (built-in HAL + hardware guards) | **Yes** (mapping templates in `apps.yaml`) | **No** (calculates plan only—user writes control logic) | **No** (optimizer only by design; control left to automations) | **Yes** (via HA integrations / APIs) | **Not directly** (requires external bridges/scripts) | **Yes** (maps 24h schedule to 6/6 Deye TOU slots + readback & transactional rollback) |
| **Supported Inverters** | **6 families natively** (GoodWe, Deye/SunSynk, Hoymiles HIT, FoxESS, Sofar, SolaX) **+ Generic / Custom YAML** | Broad list (GivEnergy, FoxESS, Solis, LuxPower, Deye/SunSynk, Sofar, Sungrow, Huawei) | Any (user writes execution layer) | Any (user writes execution layer) | Selected ecosystems (Tesla Powerwall, Sigenergy, FoxESS, SolaX, GoodWe) | Any (via HA bridges / custom scripts) | **Deye only** |
| **Tariff & Market Support** | Built-in Polish multi-zone tariffs (G11–G13s + holiday calendar) + direct PSE RCE API; custom price sensors for EU | Mature UK tariff support (Octopus Agile, etc.); other markets via custom sensors | Custom price vectors (user-supplied) | Custom price sensors (user-supplied) | Dynamic markets (Amber, Flow Power, Octopus, EPEX); no built-in PL multi-zone tariffs | Primarily DACH market (EPEX Spot / Tibber / aWATTar) | Built-in Polish DSO + URE 2026 seller catalog, Pstryk AIO, PSE/RCE, custom BUY/SELL sources |
| **Real-Time Import Guard** | **Yes** (**ImportGuard 2.0** with debounce, cooldown, and economic gate) | Partial (loop-interval & inverter-mode dependent) | None (custom automations required) | None (custom automations required) | Inverter-driver dependent | None in core (automation layer) | None (schedule-driven TOU control) |
| **Inverter EEPROM / Flash Protection** | **Yes** (deadbands, anti-flapping, persistent write counter) | User-configuration dependent | User-automation dependent | User-automation dependent | Configuration dependent | Bridge dependent | Partial (skips identical writes + readback/rollback; no deadbands or persistent wear counter) |
| **Built-In Lovelace Cards** | **Yes — 3 cards** (control + decision economics, 48h chart, autodiagnostics), bilingual EN/PL | Predbat / community cards & tables | None (basic Web UI plot in EMHASS) | Standard HA entities | Standard HA entities / custom cards | Bridge dependent | **Yes — 1 multi-view card** with auto-registered Lovelace resource (schedule, status, prices/Solcast, sales stats) |

---

## 2. Comparison with Commercial EMS Alternatives (Polish & EU Market)

| Feature / Metric | **Smart Storage EMS (SSE)** | **ProfitEMS** ([profitems.pl](https://profitems.pl/)) | **Zeronest Energy** ([zeronest.energy](https://zeronest.energy/)) | **Solbat EMS** ([solbat.pl](https://solbat.pl/)) | **GbbOptimizer** ([gbbsoft.pl](https://gbbsoft.pl/)) | **iONTEC Connect** ([connect.iontec.pl](https://connect.iontec.pl/)) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Pricing Model** | **0 PLN** (Open-Source AGPLv3) | **1,190 PLN one-time** (ProfitEMS One) or Flex sub | Hardware purchase (**~1,000–1,500 PLN**) | **1,200–1,500 PLN** DIN controller (R1 mini) | **SaaS Subscription:** ~150–250 PLN/yr (capacity-based) | DIN controller purchase (**~1,500–2,500 PLN**) |
| **Hardware Architecture** | Any mini PC / Thin Client + RS485-to-LAN adapter | Dedicated Wi-Fi gateway plugged into inverter (**EMS Connect**) | Industrial DIN modem with built-in **LTE/GSM SIM card** (**Bzyk D200**) | DIN-rail microcontroller with RS485/CAN | Pure Cloud SaaS (requires local Modbus/MQTT bridge) | DIN-rail IoT/PLC gateway (2x RS485, Wi-Fi, Ethernet) |
| **Where Optimization Runs** | **100% locally on your LAN** (Home Assistant) | **External vendor cloud** | **External vendor cloud** | **Local microcontroller** (+ vendor cloud UI) | **External vendor cloud** | **Local microcontroller** (+ central cloud) |
| **Offline Operation** | **Full local operation** (requires WAN only once/day for prices & forecast) | Holds last received setpoint only (no active optimization) | Dependent on cellular GSM; network loss = frozen plan | Operates locally on pre-loaded schedule | Fails (cloud disconnects from inverter) | Basic rules execute locally offline |
| **Decision Engine** | **Mathematical MILP / 48h MPC solver** (global cost optimum) | Daily window-based heuristic + 30-min replanning | Profile-based heuristics (*Defensive, Neutral, Aggressive*) | Tariff threshold heuristic | Cloud optimization heuristic | Simple rule-based logic + daily schedules |
| **Planning Horizon** | **48 hours (96 rolling steps)** | 24 hours (daily schedule formulated in evening) | 24 hours | 24 hours | Profile-dependent | Hourly schedule / real-time rules |
| **Battery Physics & Aging** | Strict model: Round-Trip (~81%) + *Battery Stress Cost* (LCOS) | Claimed efficiency accounting | Rough buffer slider (*Small / Medium / Large*) | Basic min/max SoC threshold | Round-trip efficiency settings | Basic min/max SoC threshold |
| **Inverter Write Frequency** | **Intelligent write-on-change:** protects Flash/EEPROM | **Documented write every 5 minutes** (risk of Flash/EEPROM wear on inverters) | 1-minute telemetry / event-driven writes | Zone-based writes | Integration-dependent | Rule-dependent |
| **Heat Pump Integration** | **Full digital HA integration** (inverter modulation, weather compensation) | **None in hardware** (requires external Home Assistant) | **None** (monitors RS485 meter balance only) | Typically single dry contact **SG Ready** (on/off) | Via external entities (Shelly / Tuya / HA) | External relay module **SG Ready** (on/off) |
| **Peak Import Mitigation** | **ImportGuard 2.0** (actively curbs compressor surges) | No active throttling mechanism | No dedicated mechanism | Standard inverter ramp response | Automation-dependent | Rule execution delay |
| **Algorithm Transparency** | **White box (100% open-source)**; full mathematical auditability | Closed-source (*black-box*) cloud | Closed-source (*black-box*) cloud | Closed-source (*black-box*) firmware | Closed-source (*black-box*) cloud | Closed-source (*black-box*) firmware |
| **Target User Profile** | Advanced prosumer optimizing home energy & smart home | Prosumer wanting turn-key mobile app with AI & grant paperwork | Installers, energy cooperatives, DSO/grid services | End-clients needing DIN-rail grant compliance | Multi-brand users without local HA infrastructure | Installers needing compliant hardware gateway |
| **Grant Compliance (e.g. PL PME 2)** | **No** (free software project) | **Yes** (NIS2, CRA, RED DA certificates, invoice) | **Yes** (NIS2, CRA, RED DA certificates, invoice) | **Yes** (certified hardware with invoice) | Program-dependent | **Yes** (CE, RoHS, EMC, LVD declarations) |

---

## 3. Detailed Analysis of Commercial Alternatives

### A. ProfitEMS
* **Strengths:** Polished mobile UI, conversational AI assistant answering battery status queries, ready-made cybersecurity certificates (NIS2, CRA, RED DA) for PME 2 subsidies.
* **Engineering Considerations:**
  * Official documentation explicitly states that setpoints are rewritten to the inverter every 5 minutes. For most hybrid inverters (e.g. Deye, FoxESS, Sofar, SolaX, GoodWe) that persist operational ToU configuration registers in non-volatile Flash/EEPROM storage (typically rated for 10k–100k cycles), 105,000+ writes per year pose a serious risk of premature microcontroller storage exhaustion.
  * Lacks relay outputs or digital bus integration for heat pumps; vendor suggests setting up Home Assistant to control the heat pump, which defeats the purpose of an external turn-key cloud gateway.

### B. Zeronest Energy
* **Strengths:** Built-in cellular LTE modem with an integrated SIM card in the **Bzyk D200** device—eliminates dependence on local Wi-Fi. Prepared for grid aggregator / DSO flexibility services (IRiESD) with the **Świetlik D300** model.
* **Engineering Considerations:**
  * Uses simplified behavioral profiles (*Defensive, Neutral, Aggressive*) rather than a formal MILP solver.
  * Requires a **~14-day learning phase** before automation begins controlling the inverter.
  * Designed primarily for grid flexibility and aggregators, not for maximizing home self-consumption or coordinating heat pump thermal storage.

### C. Solbat EMS (and related CBF EMS)
* **Strengths:** Solid DIN-rail physical enclosure; ideal for subsidy paperwork requiring a certified hardware invoice.
* **Engineering Considerations:**
  * Closed *black-box* firmware without transparency into optimization logic.
  * Thermal load integration is typically limited to a single dry contact (SG Ready), lacking variable compressor modulation.

### D. GbbOptimizer
* **Strengths:** Very wide inverter compatibility list; no home server needed.
* **Engineering Considerations:**
  * Annual subscription fee (~150–250 PLN/yr scaling with battery capacity).
  * 100% dependent on third-party cloud infrastructure.

### E. iONTEC Connect
* **Strengths:** Industrial-grade DIN-rail hardware (12–30V DC, -40°C to +75°C operating range, EMC/LVD compliance).
* **Engineering Considerations:**
  * Early product stage.
  * Rule-based automation lacking strict multi-hour mathematical optimization.

---

## 4. Decision Matrix: Which Solution Fits Your Needs?

1. **Choose Smart Storage EMS (SSE) if:**
   * You already run (or plan to run) Home Assistant on a mini PC / Thin Client (~$50–$80).
   * Your inverter is supported (GoodWe, Deye, Hoymiles, FoxESS, Sofar, SolaX, or Generic mode).
   * You have a heat pump, air conditioning, or a large battery and want **holistic thermal and electrical optimization**.
   * You demand **0 PLN purchase and 0 PLN subscription fees**, 100% local privacy, and a formal 48h MPC solver with flash memory protection.

2. **Choose ProfitEMS if:**
   * You do not want Home Assistant, prefer a simple mobile app with AI chat, and your setup is strictly PV + inverter + battery.
   * **You strictly require a commercial VAT invoice and cybersecurity compliance certificates for grant schemes (PME 2).**

3. **Choose Zeronest Energy if:**
   * The inverter is in a remote location without home Wi-Fi/LAN coverage and requires a turn-key cellular LTE connection.
   * You are working with an energy cooperative or aggregator.

4. **Choose Solbat / CBF EMS if:**
   * Your installer mandates a certified DIN-rail hardware controller solely to fulfill subsidy regulations.

5. **Choose Predbat if:**
   * You reside in the UK and use Octopus Energy dynamic tariffs, or operate a GivEnergy inverter.

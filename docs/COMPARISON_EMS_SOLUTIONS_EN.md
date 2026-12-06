# Comparison of Battery Energy Management Systems (EMS / HEMS) — Open-Source & Commercial (EU / PL)

<p align="center">
  <a href="COMPARISON_EMS_SOLUTIONS.md">🇵🇱 Polski</a> &nbsp;|&nbsp; <strong>🇬🇧 English</strong>
</p>

An objective, fact-based comparison of the most popular open-source Home Assistant battery optimizers and commercial EMS alternatives available in Europe (with a focus on Central Europe / Poland).

This document lists **verified technical facts only**—including real limitations of **Smart Storage EMS v1.5.1** itself—so you can pick the right tool for your hardware and tariff setup.

---

## 1. Open-Source Solutions in the Home Assistant Ecosystem

| Feature | **Smart Storage EMS** (`v1.5.1`) | **Predbat** (`batpred`) | **Raw EMHASS** | **HAEO** (`hass-energy/haeo`) | **PowerSync** (`bolagnaise/PowerSync`) | **Akkudoktor EOS** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **License / Cost** | Open-Source (AGPL v3), free | Open-Source, free | Open-Source (MIT), free | Open-Source, free | Open-Source (HACS) + optional cloud ($4.99/mo) / GitHub Sponsors | Open-Source, free |
| **Architecture** | Native HACS integration + required **EMHASS** add-on | Dedicated HA Add-on (or legacy AppDaemon) | Standalone HA Add-on or Docker container | Native HACS integration (no Docker add-on) | Native HACS integration (built-in solver) | Standalone backend server + community HA bridges |
| **Optimization Engine** | LP / MILP (via EMHASS) + HA control layer | Custom Python simulation / cost heuristic | LP / MILP (48h MPC) | Graph-based Linear Programming (LP) | Built-in LP solver (`powersync-optimiser`) | Genetic / predictive algorithm |
| **Configuration** | 100% UI (`Config Flow`) + EMHASS add-on setup | `apps.yaml` file (per-inverter templates) + HA helpers | Web UI / config files + custom YAML/Jinja2 in HA | HA UI (energy network graph) | HA UI (`Config Flow`) | Backend config + HA bridge setup |
| **Direct Inverter Control** | **Yes** (built-in HAL + hardware guards) | **Yes** (mapping templates in `apps.yaml`) | **No** (calculates plan only—you write all control automations) | **No** (optimizer only by design; control left to HA automations) | **Yes** (via HA integrations / APIs) | **Not directly** (requires external automations/bridges) |
| **Supported Inverters** | **6 families natively** (GoodWe, Deye/SunSynk/Sol-Ark, Hoymiles HIT, FoxESS, Sofar Solar, SolaX Power) **+ any other inverter via Generic / Custom YAML mode** (`sensor.smart_storage_ems_zalecana_akcja`) | Broad list (GivEnergy, FoxESS, Solis, LuxPower, SolarEdge, Deye/SunSynk, Sofar, Sungrow, Huawei, Tesla, Sigenergy, Enphase, SolarAssistant) | Any (user writes execution layer) | Any (user writes execution layer) | Selected ecosystems (Tesla Powerwall, Sigenergy, FoxESS, SolaX, GoodWe—integration-dependent) | Any (via HA bridges / custom scripts) |
| **Tariff & Market Support** | Built-in Polish multi-zone tariffs (G11–G13s + holiday calendar) + direct PSE RCE API; any EU tariff via custom price sensor | Mature UK tariff support (Octopus Agile, etc.); other markets via custom sensors | Custom price vectors (user-supplied) | Custom price sensors (user-supplied) | Dynamic markets (Amber, Flow Power, Octopus, EPEX, ENTSO-E); no built-in PL multi-zone tariffs | Primarily DACH market (EPEX Spot / Tibber / aWATTar) |
| **Real-Time Import Guard** | **Yes** (ImportGuard 2.0 with debounce, cooldown, and economic gate) | Partial (loop-interval & inverter-mode dependent) | None (custom automations required) | None (custom automations required) | Inverter-driver dependent | None in core (automation layer) |
| **Inverter EEPROM / Flash Protection** | **Yes** (deadbands, anti-flapping, persistent write counter) | User-configuration dependent | User-automation dependent | User-automation dependent | Configuration dependent | Bridge dependent |
| **Built-In Lovelace Cards** | **Yes — 3 cards** (control + decision economics, 48h chart, autodiagnostics), bilingual EN/PL | Predbat / community cards & tables | None (basic Web UI plot in EMHASS) | Standard HA entities | Standard HA entities / custom cards | Bridge dependent |
| **Maturity / Community** | Newer project, smaller community | Large, mature community (especially UK) | Very large global community, widely adopted | New, actively developed | Growing community (AU / UK / EU) | Large German-speaking (DACH) community |

---

## 2. Comparison with Commercial EMS Alternatives (EU / PL Market)

| Feature | **Smart Storage EMS** (`v1.5.1`) | **GbbOptimizer** (`gbbsoft.pl`) | **Solbat EMS** (e.g. `R1 mini`) & DIN-rail boxes (CBF EMS, ProfitEMS) |
| :--- | :--- | :--- | :--- |
| **Pricing Model** | **Free** (Open-Source, AGPL v3) | **SaaS Subscription:** ~100–200 PLN/yr (10–30 kWh; scales with capacity) | **Hardware Purchase:** ~1,200–1,300 PLN (Solbat R1 mini) |
| **Execution** | **100% local** (inside your Home Assistant) | **Cloud SaaS** (often + local bridge / dongle redirect / HA) | **Local DIN-rail box** (often paired with vendor cloud/UI) |
| **Code Transparency** | 100% open source (every decision & vector auditable) | Closed source (*black-box*) | Closed firmware (*black-box*) |
| **Home Assistant Required** | **Yes** (+ EMHASS add-on) | No (integrates with HA, Shelly, Tuya, Supla) | No (standalone via RS485/CAN) |
| **Inverter Support** | 6 families natively + any inverter via Generic / Custom YAML mode ([guide](HOWTO_GENERIC_INVERTER_YAML_EN.md)) | Very broad (Victron, Deye, Sofar, GoodWe, Sungrow, Solis, Hoymiles, Afore, Hinen, Solarman, HA) | Very broad (Deye, Sofar, FoxESS, GoodWe, SolaX, Hoymiles, Growatt, Solplanet, etc.) |
| **Subsidy / Grant Compliance (e.g. PL PME 2)** | **No** (open-source software without commercial hardware certification) | Program-dependent (SaaS, no physical certified controller) | **Yes** (commercial hardware with invoice & grant documentation) |
| **Smart Home Integration** | Full native access to the entire HA ecosystem | Good (EV, Shelly, Tuya, Supla, HA) | Limited (typically built-in 10 A relays / SG Ready contacts) |

---

## 3. Complementary Tools (Often Confused with Full Battery EMS)

* **evcc (`evcc-io/evcc`):** The open-source gold standard for solar-surplus EV charging (phase switching, wide wallbox support, dynamic tariffs). Includes basic battery discharge lockouts during EV charging, but is not a 48h whole-home battery optimizer. Works great **alongside** an EMS.
* **Energy Hub Poland:** Polish HACS integration for RCE/TGE spot prices, OSD tariffs, and tariff simulation. Data & analytics layer only—does not control inverters.
* **Batcontrol (`MaStr/batcontrol`):** Lightweight German Docker/HA add-on for dynamic-tariff battery arbitrage (Tibber/aWATTar/EPEX), popular on Fronius/SMA/BYD.
* **SEM Community (`traktore-org/sem-community`):** Fast 10-second rule-based PV surplus router without 48h forecasting or tariff arbitrage.

---

## 4. Honest Summary: Which One Fits Your Setup?

* **Choose Smart Storage EMS (`v1.5.0`) if:** you run Home Assistant with one of the 6 supported inverter families (GoodWe, Deye/SunSynk, Hoymiles, FoxESS, Sofar, SolaX), want **zero subscription fees**, UI-driven setup instead of `apps.yaml`, built-in EEPROM protection, ImportGuard 2.0, and ready-to-use Polish/EU tariff handling—and you are fine running the EMHASS add-on.
* **Choose Predbat if:** you are on UK tariffs (Octopus Energy), run GivEnergy / Solis / Huawei / SolarEdge, or prefer mature `apps.yaml` templates.
* **Choose Raw EMHASS or HAEO if:** you want to design a custom mathematical topology from scratch (multiple deferrable loads, multi-battery graphs) and write your own HA control automations.
* **Choose GbbOptimizer if:** you prefer not to maintain HA/EMHASS yourself, use an inverter not yet supported by Smart Storage EMS (e.g. Victron, Sungrow, Afore), and accept cloud dependency and an annual fee.
* **Choose a commercial DIN-rail controller (e.g. Solbat EMS) if:** you do not use Home Assistant or need a certified hardware EMS invoice for a government grant program.

### Honest Limitations of Smart Storage EMS `v1.5.1` (Current State)
1. **External EMHASS dependency:** requires installing and configuring the EMHASS add-on/container separately (including `set_use_battery: true` and an API token if enabled).
2. **6 families with native HAL drivers:** other brands (Huawei, Fronius, SMA, SolarEdge, Victron, Growatt, Tesla) are supported via **Generic / Custom YAML mode**, which requires adding a short YAML automation in HA ([ready-to-use example](HOWTO_GENERIC_INVERTER_YAML_EN.md)).
3. **No commercial subsidy certification:** open-source software cannot be billed as a certified hardware EMS for grant programs that require one.
4. **Smaller community:** newer than Predbat or EMHASS, meaning fewer community-written guides for edge-case setups.

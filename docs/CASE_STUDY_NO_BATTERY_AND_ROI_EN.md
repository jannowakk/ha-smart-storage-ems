# Case Study: 120 m² House with Heat Pump and 6 kWp PV WITHOUT Battery Storage & Investment ROI Analysis

## Tariff Comparison Without a Battery and Payback Calculation for a Hybrid Inverter + 5–20 kWh LFP Storage

**Engineering and investment guide for homeowners with a 120 m² single-family house, air-to-water heat pump, and 6 kWp PV system.**  
*100% anonymized physical, technical, and market data (Polish electricity tariffs, RCE net-billing, and subsidy framework).*

---

## 1. Introduction: Energy Profile of a 120 m² House with a Heat Pump and 6 kWp PV

Reference house profile: **120 m²** floor area (modern WT2017/WT2021 insulation standard, 3–4 residents, underfloor heating with a 5–7 kW air-to-water heat pump) and a **6 kWp PV installation**:

### Annual Energy Balance:
* **Heat pump consumption (space heating + DHW):** ~3,800 kWh / year (~75% occurs between November and March).
* **Household base load (appliances, lighting, ventilation):** ~3,000 kWh / year.
* **Total annual electricity demand:** **6,800 kWh / year**.
* **Annual 6 kWp PV generation:** **~6,000 kWh / year** (~4,500 kWh Apr–Sep, ~1,500 kWh Oct–Mar).

---

## 2. Tariff Benchmark WITHOUT Battery Storage

When a home has **NO battery storage**:
1. **Low PV self-consumption:** On sunny days, a 6 kWp array produces 4–5 kW while the house draws only 0.3–0.6 kW during working hours. Without a battery, self-consumption stays at roughly **25%** (~1,500 kWh/year).
2. **Forced PV export:** **4,500 kWh / year** is exported to the grid at wholesale RCE rates (~1,260 PLN/year prosumer deposit at an average 0.28 PLN/kWh net).
3. **Net grid import:** **5,300 kWh / year**.

### Annual Cost of Importing 5,300 kWh from the Grid (NO Battery):

| Tariff / Model | Billing Structure | Load Profile Without Battery | Annual Grid Purchase Cost [PLN gross] | Avg Cost per kWh [PLN] | vs. Best Option |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **G12w** | 2-zone + weekends | 45% peak (1.15 PLN), 55% off-peak & weekend (0.65 PLN) | **4,637.50 PLN** | **0.875 PLN/kWh** | **BEST WITHOUT BATTERY** |
| **G11** | Flat 1-zone | 100% flat (0.95 PLN/kWh 24/7) | **5,035.00 PLN** | **0.950 PLN/kWh** | +397.50 PLN (+8.6%) |
| **G13** | 3-zone (hits expensive T2 peak) | 30% T1 (0.90 PLN), 35% T2 peak (1.49 PLN), 35% T3 (0.62 PLN) | **5,345.05 PLN** | **1.008 PLN/kWh** | +707.55 PLN (+15.3%) |
| **Dynamic Tariff (Day-Ahead RCE)** | Wholesale RCE + distribution | Winter heating coincides with evening market spikes (~1.25 PLN avg) | **6,625.00 PLN** | **1.250 PLN/kWh** | **+1,987.50 PLN (+42.8% TRAP)** |

### Key Takeaways Without a Battery:
* **G13 without storage is a trap:** The expensive afternoon peak T2 (**1.49 PLN/kWh** between 16:00 and 21:00 in winter) makes G13 **708 PLN/year more expensive** than G12w.
* **G12w is the safest tariff without a battery:** Cheap weekends (0.65 PLN) and night valleys protect the winter heating budget.
* **Dynamic pricing creates a severe winter penalty:** Running a heat pump during windless winter evenings at 600–900 PLN/MWh wholesale adds nearly 2,000 PLN/year to the bill.

---

## 3. What Does Battery Storage + Smart EMS Change?

Adding a battery flips the tariff ranking—**it unlocks 3-zone G13 and shifts nearly 95% of grid imports into the cheapest T3 valley (0.62 PLN/kWh)**.

```mermaid
flowchart TD
    subgraph Summer["Summer Season (April – October)"]
        PV["6 kWp PV Array"] --> BAT_DAY["Battery Charging (0 PLN)"]
        BAT_DAY --> HOME_NIGHT["Overnight House Load (6–8 kWh)"]
        PV -->|Surplus| GRID_EXP["Grid Export at RCE (~0.28 PLN)"]
    end

    subgraph Winter["Winter Season (November – March)"]
        GRID_T3["G13 T3 Valley (0.62 PLN gross)"] -->|EMS night charge| BAT_WINTER["Battery Charged to 100%"]
        BAT_WINTER -->|Discharge 16:00–21:00| HOME_PEAK["House & Heat Pump (Avoids T2: 1.49 PLN)"]
    end
```

1. **Spring–Summer:** The battery captures daytime PV surplus for overnight use (6–8 kWh/night). Retaining energy instead of exporting saves **~0.44 PLN per kWh**.
2. **Winter:** The EMS charges in the night T3 valley (0.62 PLN) and discharges during the T2 peak (1.49 PLN). Net tariff arbitrage gain is **~0.78 PLN per kWh**.

---

## 4. Reference Hardware Architecture: GoodWe GW10K-ET + Lynx D (5–20 kWh)

Unlike classic tower batteries that require an expensive standalone top PCU/BMS controller, modular integrated LFP systems such as **GoodWe Lynx Home D (LX D5.0-10)** embed the BMS and DC/DC converter inside each 5 kWh module:
* A single 5 kWh module can operate independently on a high-voltage hybrid inverter.
* Only a basic floor base / wall mount (~350 PLN gross) is required beyond the modules themselves.

### Typical Market Costs (Poland, gross):
1. **3-Phase Hybrid Inverter (GoodWe GW10K-ET-20 AFCI):** ~6,800 PLN hardware (~8,000 PLN installed with AC/DC protection & UPS backup).
2. **Single 5 kWh LFP Module (LX D5.0-10 with integrated BMS/PCU):** ~6,200 PLN / module.
3. **Base & Cabling:** ~350 PLN.
4. **Installation & Commissioning:** 1,000–1,800 PLN depending on stack size.

---

## 5. Comparison of 4 Capacity Variants (120 m² House, 6 kWp PV)

| Metric | 1× 5 kWh | 2× 5 kWh (10 kWh) | 3× 5 kWh (15 kWh) | 4× 5 kWh (20 kWh) |
| :--- | :---: | :---: | :---: | :---: |
| **Nominal capacity** | 5.0 kWh | 10.0 kWh | 15.0 kWh | 20.0 kWh |
| **Usable capacity (90% DoD)** | 4.5 kWh | 9.0 kWh | 13.5 kWh | 18.0 kWh |
| **Extra PV self-consumption / yr** | +750 kWh | +1,350 kWh | +1,500 kWh *(plateau)* | +1,550 kWh *(plateau)* |
| **Winter tariff arbitrage (T3 → T2)** | 380 kWh | 720 kWh | 1,000 kWh | 1,250 kWh |
| **Total annual shifted energy** | **1,130 kWh** | **2,070 kWh** | **2,500 kWh** | **2,800 kWh** |
| **Annual bill savings (G13 + EMS)** | **~630 PLN / yr** | **~1,162 PLN / yr** | **~1,448 PLN / yr** | **~1,667 PLN / yr** |

*Energy balance note:* Because summer overnight demand in a 120 m² house rarely exceeds 7–8 kWh, 15 kWh and 20 kWh batteries hit a summer self-consumption plateau.

---

## 6. Real-World Investment Cost & Payback (ROI)

Calculations below reflect Polish subsidy rules (**Mój Prąd 6.0**: 50% grant up to 16,000 PLN + **12% PIT thermomodernization tax relief** on out-of-pocket spend).

### SCENARIO A: Battery Upgrade (Existing Compatible Hybrid Inverter)

| Line Item | 5 kWh | 10 kWh | 15 kWh | 20 kWh |
| :--- | :---: | :---: | :---: | :---: |
| **Gross installed cost** | **7,500 PLN** | **14,000 PLN** | **20,500 PLN** | **27,000 PLN** |
| **Subsidy (50% up to 16k PLN)** | -3,750 PLN | -7,000 PLN | -10,250 PLN | -13,500 PLN |
| **Tax relief (12% PIT)** | -450 PLN | -840 PLN | -1,230 PLN | -1,620 PLN |
| **NET OUT-OF-POCKET COST** | **3,300 PLN** | **6,160 PLN** | **9,020 PLN** | **11,880 PLN** |
| **Annual bill savings** | 630 PLN/yr | 1,162 PLN/yr | 1,448 PLN/yr | 1,667 PLN/yr |
| **Payback without subsidies** | 11.9 yrs | 12.0 yrs | 14.2 yrs | 16.2 yrs |
| **REAL PAYBACK (Grant + Tax Relief)** | **5.2 yrs** | **5.3 yrs (SWEET SPOT)** | **6.2 yrs** | **7.1 yrs** |

### SCENARIO B: Full Retrofit (Replacing On-Grid Inverter with Hybrid + Battery)

| Line Item | 5 kWh + Hybrid | 10 kWh + Hybrid | 15 kWh + Hybrid | 20 kWh + Hybrid |
| :--- | :---: | :---: | :---: | :---: |
| **Gross installed cost** | 15,500 PLN | 22,000 PLN | 28,500 PLN | 35,000 PLN |
| **NET OUT-OF-POCKET (after Grant + PIT)** | **10,340 PLN** | **13,200 PLN** | **16,060 PLN** | **18,920 PLN** |
| **REAL PAYBACK (with new inverter)** | **16.4 yrs** | **11.4 yrs** | **11.1 yrs** | **11.3 yrs** |
| **Payback after selling old on-grid (~2,500 PLN)** | **12.4 yrs** | **9.2 yrs** | **9.4 yrs** | **9.9 yrs** |

---

## 7. Engineering Verdict for a 120 m² House with 6 kWp PV

1. **Economic & Technical Winner: 10 kWh (2 modules)**  
   Out-of-pocket cost of **6,160 PLN** (upgrade scenario) with a **5.3-year payback** against a 10-year warranty. 9.0 kWh usable capacity covers both a full summer night (6–8 kWh) and the entire 5-hour winter T2 peak (16:00–21:00).
2. **Backup-Oriented Option: 15 kWh (3 modules)**  
   Only ~2,860 PLN extra out-of-pocket (~6.2-year payback) if winter outage resilience (UPS backup) or future EV/PV expansion is a priority.
3. **Not Recommended for This Profile:**
   * **5 kWh:** Depletes halfway through the 5-hour winter T2 peak, forcing 1.49 PLN/kWh imports in the evening.
   * **20 kWh:** Oversized for a 120 m² house—cannot be fully cycled overnight in summer, pushing payback past 7 years (10+ years with a new inverter).

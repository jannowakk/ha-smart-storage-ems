# 👴 Simple Step-by-Step Guide: Deye Inverter Setup for Smart Storage EMS

<p align="center">
  <a href="INSTRUKCJA_DLA_OPORNYCH_DEYE.md">🇵🇱 Polski</a> &nbsp;|&nbsp; <strong>🇬🇧 English</strong>
</p>

<p align="center">
  <strong>Beginner-friendly guide – simple installation and setup without technical jargon.</strong>
</p>

If you want an easy, stress-free setup without complicated engineering terms, this guide walks you through configuring your **Deye** (as well as SunSynk and Sol-Ark) hybrid inverter in 4 straightforward steps.

---

## 🛑 What do you need before starting?

Before configuring Smart Storage EMS in Home Assistant, ensure:
1. **Your Deye inverter is connected to Home Assistant** (e.g. via direct RS485 cable with ESPHome Lewa-Reka or via the Solarman integration — if it is not yet connected, see **STEP 0** below).
2. **The EMHASS add-on is installed and running** with **`set_use_battery: true`** (see the [EMHASS Setup Guide](HOWTO_INSTALL_EMHASS.md)).
3. **No other inverter control integrations are running in parallel** (disable/remove *Deye Energy Manager* or legacy HA automations that overwrite Deye registers).

---

## ✅ Deye Pre-Flight Checklist (Check Before Starting or Asking for Help)

90% of first-time Deye issues come down to one of these 7 settings in the inverter or a conflict in HA:

1. **Wiring Topology & `System Work Mode`:**
   - Whole house wired to **LOAD** output → set **`Zero Export to Load`** and `Load First`. Do **not** switch to `Zero Export to CT` without installed and calibrated CT clamps (otherwise Deye will report negative load readings).
   - House wired on the **GRID** side (with CT clamps on the main feed) → set **`Zero Export to CT`** and `Load First`.
2. **`Time of Use` (ToU) Table on the Deye Inverter:**
   - Enable the **`Time of Use` (ON)** checkbox — leaving ToU unchecked in Zero Export modes often makes Deye treat the battery strictly as a blackout-only UPS and refuse to discharge to on-grid loads.
   - Set base values in active ToU slots to: **SOC = `20%`** (not `100%`! Deye only discharges when `Current SoC > ToU SoC`), **Power > 0 W**, and **`Grid Charge` unchecked**.
3. **Zero Conflicts in Home Assistant:**
   - Disable / uninstall *Deye Energy Manager* and any old automations controlling Deye. Map only native inverter entities (ESPHome RS485 or Solarman) in Smart Storage EMS.
4. **HOLD Strategy & Current Limits in EMS:**
   - If your house is on the **LOAD** output, set the HOLD strategy to **`Time of Use SOC (EPS/LOAD Safe)`** and map your ToU target SOC entity (e.g. `number.deye_time_of_use_soc_point_1`).
   - Explicitly enter your current caps (`Max Discharge Current` and `Max Grid Charge Current`, e.g. `100 A` / `200 A`).
   - If the battery does not power the house, check whether `Max Discharge Current` is stuck at `0 A` or whether your **BMS** clamped `BMS Discharge Current Limit` to `0 A`.
5. **Off-Grid Sensor (`ac_grid_relay` / `grid_status`):**
   - Deye's grid relay reports `ON` when grid power **is present**. If mapped, enable **Invert Off-Grid sensor logic** (or leave the field blank during initial testing).
6. **EMHASS (`set_use_battery: true`):**
   - Verify that `sensor.p_batt_forecast` is published in Home Assistant.
7. **First 24h in Observer Mode (Dry-Run):**
   - New installations from `v1.5.7` start in Observer Mode by default. Verify the 48h schedule on the chart card first. Remember: when EMS shows **Standby** (cheap tariff window or below winter `Min SoC`), the battery is **intentionally** held for expensive peak hours.

> [!NOTE]
> **Still stuck? Include all 4 items in a single post so we don't have to guess:**
> 1. Smart Storage EMS version + connection type (**ESPHome RS485** vs **Solarman Wi-Fi**).
> 2. House wiring topology (**LOAD** vs **GRID/CT**).
> 3. Inverter/app screenshots of **System Work Mode** + the **Time of Use table**.
> 4. HA screenshot of the **Smart Storage EMS diagnostic card** + current states of 4 Deye entities (`Work Mode`, `Grid Charge`, `Max Discharge Current`, `ToU SOC`).

---

## 🔌 STEP 0: Don't have Deye in Home Assistant yet? (2 Simple Ways)

Before configuring Smart Storage EMS, Home Assistant needs to see your inverter. If you are starting from scratch, pick one of these two paths:

### Option A — Quickest Start, Zero Cables (Factory Solarman Wi-Fi Stick)
Great for a fast test and **Observer Mode** (free, ~10 minutes):
1. In your router settings, assign a **static IP address** (DHCP reservation) to the factory Wi-Fi dongle plugged into your Deye inverter.
2. In Home Assistant, open **Settings → Marketplace** and install the **`Solarman`** integration (`davidrapan/ha-solarman` — supports both reading and writing registers).
3. Go to **Settings → Devices & Services → Add Integration → Solarman**, enter the dongle's local IP address and **logger serial number (SN)** from the sticker, and select your Deye model.
4. Your inverter sensors and controls will appear in Home Assistant shortly. *(Note: the Wi-Fi stick refreshes every few to several seconds and can occasionally drop write frames on weak Wi-Fi — for rock-solid 24/7 EMS control, Option B is recommended.)*

### Option B — Best for 24/7 EMS Control (Wired RS485, No Soldering)
The gold standard for automated battery control (<50 ms response, zero lag, 100% local):
1. Get a pre-assembled **ESP32 + RS485** module with an **RJ45** plug and [Lewa-Reka/esphome-deye-inverter](https://github.com/Lewa-Reka/esphome-deye-inverter) firmware (no soldering or coding required).
2. On your Deye inverter screen (*Advanced Function → Modbus*), verify that **Slave** mode is enabled with address **01**.
3. Plug the RJ45 cable into the inverter's **Modbus / RS485** port, connect USB power, and join the module to your Wi-Fi network.
4. Home Assistant will automatically discover the new **ESPHome** device with ready-to-use entities matching the examples below 1:1.

---

## 🧭 The 4-Step Setup Wizard (What to enter in each field)

In Home Assistant, navigate to:
**Settings** ➔ **Devices & Services** ➔ **Add Integration** ➔ search for **Smart Storage EMS**.

You will see 4 consecutive screens (steps). Here is a simple cheat-sheet for each field:

---

### STEP 1: Basic Sensors of Your House and Battery

On this screen, you choose the sensors measuring electricity flow in your home.

1. **Inverter Type:**
   - Select from the dropdown: **`Deye / SunSynk / Sol-Ark [BETA]`**.
2. **Battery State of Charge Sensor (SoC):**
   - Select the sensor showing battery percentage (with unit `%`).
   - *Example for ESPHome:* `sensor.deye_inverter_battery_soc`
3. **Battery Power Sensor:**
   - The sensor showing instantaneous battery charging/discharging power in Watts (`W`).
   - *Example:* `sensor.deye_inverter_battery_power`
4. **Current PV Power Sensor:**
   - The sensor measuring total solar panel generation in Watts (`W`).
   - *Example:* `sensor.deye_inverter_total_pv_power`
5. **House Consumption Load Sensor (House Load):**
   - The sensor showing how many Watts your house appliances are consuming right now.
   - *Example:* `sensor.deye_inverter_load_total_power`
6. **Grid Import Power Sensor:**
   - ⚠️ **MOST CRITICAL FIELD:** Choose the sensor measuring **instantaneous active power drawn from the grid in Watts [W]** (positive value when taking power from the utility grid).
   - ❌ **NEVER USE:** Do not select total cumulative energy in **kWh**! Passing a kWh sensor will trick the system into thinking you are consuming massive megawatts and block normal battery operation.
   - *Example:* `sensor.deye_inverter_grid_import_power` (or an active power sensor from your electrical panel meter).
7. **Off-Grid / Backup Binary Sensor (optional):**
   - If you don't know what this is or don't have one – **leave this field empty**.
   - If you map a Deye grid-presence relay (e.g. `binary_sensor.*_ac_grid_relay`, where `ON` means grid power is **present**), enable the **Invert Off-Grid sensor logic** toggle right below it so the EMS only pauses during an actual grid outage.
8. **Enable Inverter Write Counter Diagnostic Sensor:**
   - Leave this checked (enabled). It counts how many times EMS changes settings in your inverter to ensure your memory is protected.

Click **Submit** to proceed to Step 2.

---

### STEP 2: Deye Inverter Control Buttons and Dials

On this screen, you map the switches and numbers that Smart Storage EMS will use to control your battery.

> [!TIP]
> **Safe Observer Mode:** If you just want to preview charts, schedules, and recommendations without having EMS physically touch your inverter, **leave all fields below empty**! You can easily fill them in later in Options once you feel confident.

1. **Deye: Inverter Work Mode (`select`):**
   - Select your Deye work mode entity.
   - *Example:* `select.deye_inverter_system_work_mode`
   - *Purpose:* Switches the inverter between powering the house from battery (`Zero Export to Load`) and exporting power during peak prices (`Selling First`).
2. **Deye: Battery Grid Charging Switch (`switch`):**
   - Select the switch that toggles charging the battery from AC grid power.
   - *Example:* `switch.deye_inverter_battery_grid_charging`
3. **Deye: Solar Sell Switch (`switch`):**
   - Select the switch that allows exporting solar/battery energy to the grid.
   - *Example:* `switch.deye_inverter_solar_sell`
4. **Deye: Maximum Battery Charge Current (`number`):**
   - The slider or number setting maximum charge current in Amperes.
   - *Example:* `number.deye_inverter_maximum_battery_charge_current`
5. **Deye: Maximum Battery Discharge Current (`number`):**
   - The slider or number setting maximum discharge current in Amperes.
   - *Example:* `number.deye_inverter_maximum_battery_discharge_current`
6. **Deye: HOLD (Standby) Strategy:**
   - Select **`Time of Use SOC (EPS/LOAD Safe - Recommended)`** — freezes the battery by raising ToU SOC to `100%` **without touching Max Discharge Current**, keeping full EPS/LOAD backup power available during a blackout.
   - *Required field below:* **Deye: Time of Use Target SOC Entity** (e.g. `number.deye_time_of_use_soc_point_1`).
7. **Deye: Explicit Current Caps (`Max Discharge` / `Max Grid Charge`):**
   - Enter your safe limits in Amperes (e.g. `100` or `200`) so restarts always restore your exact limit instead of the inverter's hardware maximum.
8. **Deye: Battery Voltage Sensor (`sensor`):**
   - Sensor reading live battery voltage in Volts.
   - *Example:* `sensor.deye_inverter_battery_voltage`
9. **Deye: Battery Nominal Voltage:**
   - Enter your battery's nominal voltage (for standard 48V / 51.2V LiFePO4 batteries, enter **`51.2`**).

Click **Submit** to proceed to Step 3.

---

### STEP 3: Connection to the EMHASS Optimization Engine

1. **EMHASS URL:**
   - Enter: `http://localhost:5000` (the default port of the EMHASS add-on).
2. **API Token:**
   - If using the standard local add-on without password protection, **leave blank**.
3. **Horizon Steps:**
   - Enter: **`96`** (means 48 hours forward in 30-minute intervals).
4. **Cost Function:**
   - Select: **`Auto (Winter: cost, Summer: self-consumption, Price spike: profit)`**.

Click **Submit** to proceed to Step 4.

---

### STEP 4: Energy Tariffs and Electricity Prices

1. **Grid Buy Pricing Model (Tariff):**
   - Select your electricity tariff:
     - For flat rate ➔ select **`Tariff G11 (Flat rate)`**.
     - For day/night weekend tariffs ➔ select **`Tariff G12w (Weekend)`** or **`Tariff G12`**.
     - For 3-zone tariffs ➔ select **`Tariff G13`** or **`Tariff G13s`**.
2. **Tariff Zone Rates (e.g. T1, T2, T3):**
   - Enter your gross prices in your local currency per kWh (e.g. `0.62`, `0.90`, `1.49`).
3. **Energy Export Pricing Model (Sell):**
   - Select **`Official PSE S.A. API (RCE-PLN)`** – Smart Storage EMS fetches live market prices automatically without needing extra sensors!
4. **PSE RCE Price Multiplier:**
   - If your market settlement includes VAT, leave it at **`1.23`**.
5. **Custom 48h Forecast Sensors:**
   - ⚠️ **GOLDEN RULE:** Any field starting with *“Custom...”* **SHOULD BE LEFT EMPTY**! The integration features complete built-in autonomous algorithms that compute all required solar and load profiles for you.

Click **Submit** – you are done! Smart Storage EMS is now fully configured.

---

## ❓ Frequently Asked Questions (FAQ)

### 1. How do I know if everything is running?
Check your Home Assistant dashboard – you will see a new **Smart Storage EMS** chart card. Within a couple of minutes (after the first solver cycle), a colored 48-hour schedule will appear showing planned charging, discharging, and standby periods.

### 2. Why is my battery idling in the middle of the night?
If you have a night tariff (e.g. G12w or G13), the system deliberately freezes your battery in **Standby Mode** because grid electricity is very cheap. Your battery capacity is saved for the morning and evening expensive peak hours.

### 3. How do I adjust my tariff prices later?
Go to:
**Settings** ➔ **Devices & Services** ➔ **Smart Storage EMS** ➔ click **Configure**. You can adjust any price or setting at any time.

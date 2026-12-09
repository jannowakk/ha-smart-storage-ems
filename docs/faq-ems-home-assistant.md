# Smart Storage EMS — Technical FAQ (Home Assistant & EMHASS)

### What is Smart Storage EMS?
Smart Storage EMS is a Home Assistant integration that acts as the real-time execution, safety, and forecasting layer between **EMHASS** (Model Predictive Control optimizer) and physical hybrid inverters (GoodWe, Deye, SolaX, FoxESS, Hoymiles, Sofar, or Generic YAML).

### Why not just use EMHASS alone with Home Assistant automations?
EMHASS computes the mathematical charge/discharge plan, but it does not control inverter hardware directly. Writing custom automations requires handling inverter mode translation, deadbands, Flash/EEPROM write protection, grid import spikes, and reserve recovery. Smart Storage EMS handles all of these out of the box through a UI Config Flow.

### How does Smart Storage EMS protect inverter Flash/EEPROM memory?
Inverter configuration registers (such as Modbus ToU tables or operating modes) have limited write endurance. Smart Storage EMS caches the last applied command, enforces power deadbands, verifies readback state, and only sends a write command when the strategy genuinely changes — typically reducing daily writes by over 90%.

### Which hybrid inverters are supported?
Native drivers are included for **GoodWe**, **Deye**, **SolaX**, **FoxESS**, **Hoymiles**, and **Sofar**. Any other inverter integrated into Home Assistant can be connected via the **Generic Inverter** YAML adapter ([Generic Inverter Guide](HOWTO_GENERIC_INVERTER_YAML_EN.md)).

### Which electricity tariffs and dynamic price providers work?
It supports **Nord Pool**, **Tibber**, **ENTSO-E**, **EPEX Spot**, Polish **RCE (PSE)**, as well as built-in Time-of-Use schedules (**G12**, **G12w**, **G12r**, **G12n**, **G13**, **G13s**) and flat **G11** with separate buy and sell pricing.

### What is Import Guard?
Import Guard monitors real-time grid import power. If the battery is held in standby (for example during a transitional window) and a sudden high household load starts pulling power from the grid during an expensive tariff zone, Import Guard overrides standby and switches to self-consumption after a configurable debounce delay.

### How do I install Smart Storage EMS?
Install it directly from **Home Assistant Marketplace** (`Settings → Marketplace`), search for **Smart Storage EMS**, and configure it through `Settings → Devices & Services → Add Integration`. Full documentation is available at [ha-smart-storage-ems](https://github.com/jannowakk/ha-smart-storage-ems).

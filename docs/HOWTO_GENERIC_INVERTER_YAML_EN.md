# 🔧 Custom Inverter Control in YAML (Generic Mode — Huawei, Fronius, SMA, SolarEdge, Victron, Growatt)

<p align="center">
  <a href="HOWTO_GENERIC_INVERTER_YAML.md">🇵🇱 Polski</a> &nbsp;|&nbsp; <strong>🇬🇧 English</strong>
</p>

Starting with **`v1.5.1`**, **Smart Storage EMS** includes a **`Generic / Custom YAML (Sensors Only)`** inverter profile. It lets you use the full optimization, tariff, forecast, Dynamic Min SoC, ImportGuard 2.0, and Lovelace card stack with **any hybrid inverter brand** that does not yet have a native HAL driver.

---

## 1. Setup
1. In the **Smart Storage EMS** setup wizard, choose:  
   **`Generic / Custom YAML (Sensors Only — Huawei, Fronius, SMA, Victron...)`**.
2. Map only your read-only telemetry sensors (battery SoC, PV power, house load, and optionally grid import and battery power).
3. The wizard **skips the inverter actuator step**—the integration performs zero hardware register writes.

---

## 2. Control Entities Exposed for YAML Automations

* **`sensor.smart_storage_ems_zalecana_akcja`** — stable, language-independent `enum` sensor returning one of 5 exact states:
  * `self_consumption` — normal self-use (cover house load from PV and battery),
  * `hold_standby` — hold battery / block discharge (Min SoC reserve protection or cheap-valley preservation),
  * `force_charge` — charge battery from grid (cheap valley / MPC schedule),
  * `export_pv` — export PV surplus directly to grid during high sell prices,
  * `force_discharge` — discharge battery to grid (optional arbitrage).
* **Attributes on `sensor.smart_storage_ems_zalecana_akcja`:**
  * `reason_code` (e.g., `import_guard`, `reserve_protection`, `cheap_valley_hold`, `pv_export_high_rce`, `mpc_force_charge`),
  * `target_power_w` (recommended charge/discharge power in Watts),
  * `dynamic_min_soc_pct` (current dynamic reserve threshold in `%`).

---

## 3. Ready-to-Use Generic YAML Automation Example

Paste this into your Home Assistant automations and replace `select.my_inverter_*` / `number.my_inverter_*` with the entities exposed by your inverter integration (Huawei Solar, Fronius, Victron Modbus, SolarEdge, Growatt, etc.):

```yaml
alias: "Smart Storage EMS -> My Inverter (Generic YAML)"
description: "Maps sensor.smart_storage_ems_zalecana_akcja to any hybrid inverter."
mode: restart
triggers:
  - trigger: state
    entity_id: sensor.smart_storage_ems_zalecana_akcja
  - trigger: state
    entity_id: sensor.smart_storage_ems_moc_zadana
conditions:
  - condition: not
    conditions:
      - condition: state
        entity_id: sensor.smart_storage_ems_zalecana_akcja
        state:
          - unknown
          - unavailable
actions:
  - variables:
      action_code: "{{ states('sensor.smart_storage_ems_zalecana_akcja') }}"
      power_w: "{{ state_attr('sensor.smart_storage_ems_zalecana_akcja', 'target_power_w') | int(0) | abs }}"
  - choose:
      # 1. Force charge from grid
      - conditions:
          - condition: template
            value_template: "{{ action_code == 'force_charge' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.my_inverter_work_mode
            data:
              option: force_charge
          - action: number.set_value
            target:
              entity_id: number.my_inverter_charge_power
            data:
              value: "{{ [500, power_w] | max }}"

      # 2. Standby / Reserve hold / High-RCE PV export
      - conditions:
          - condition: template
            value_template: "{{ action_code in ['hold_standby', 'export_pv'] }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.my_inverter_work_mode
            data:
              option: standby

      # 3. Optional forced grid export
      - conditions:
          - condition: template
            value_template: "{{ action_code == 'force_discharge' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.my_inverter_work_mode
            data:
              option: force_discharge
          - action: number.set_value
            target:
              entity_id: number.my_inverter_discharge_power
            data:
              value: "{{ [500, power_w] | max }}"

      # 4. Normal self-consumption (also triggered by ImportGuard 2.0)
      - conditions:
          - condition: template
            value_template: "{{ action_code == 'self_consumption' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.my_inverter_work_mode
            data:
              option: self_use
```

> [!TIP]
> **EEPROM / Flash protection:** If your inverter stores power-limit changes in non-volatile EEPROM, remove `sensor.smart_storage_ems_moc_zadana` from `triggers` (or add a deadband condition of >= `300 W`) so registers are written only on actual mode transitions.

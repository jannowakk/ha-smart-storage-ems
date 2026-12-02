# 🔧 Własne sterowanie falownikiem w YAML (Tryb Generic — Huawei, Fronius, SMA, SolarEdge, Victron, Growatt)

<p align="center">
  <strong>🇵🇱 Polski</strong> &nbsp;|&nbsp; <a href="HOWTO_GENERIC_INVERTER_YAML_EN.md">🇬🇧 English</a>
</p>

Od wersji **`v1.5.1`** integracja **Smart Storage EMS** posiada profil **`Generic / Custom YAML (Sensors Only)`**. Pozwala on korzystać z całej logiki optymalizacyjnej (EMHASS 48h, polskie taryfy G11–G13s, API PSE RCE, Solcast/Open-Meteo, Dynamiczny Min SoC, ImportGuard 2.0, 3 karty Lovelace) na **dowolnym falowniku hybrydowym**, dla którego nie ma jeszcze dedykowanego sterownika HAL.

---

## 1. Jak skonfigurować tryb Generic?
1. W kreatorze **Smart Storage EMS** jako typ falownika wybierz:  
   **`Generic / Custom YAML (Sensors Only — Huawei, Fronius, SMA, Victron...)`**.
2. Wskaż wyłącznie podstawowe sensory odczytowe swojej instalacji (SoC baterii, moc PV, moc domu, opcjonalnie import z sieci i moc baterii).
3. Kreator **pominie krok z rejestrami wykonawczymi falownika** — integracja nie wykona żadnych zapisów sprzętowych (0 zapisów EEPROM).

---

## 2. Jakie sensory wykorzystujesz w YAML?

Integracja wystawia stabilny, niezależny od języka sensor typu `enum`:

* **`sensor.smart_storage_ems_zalecana_akcja`** — zawsze przyjmuje dokładnie jedną z 5 wartości:
  * `self_consumption` — normalna autokonsumpcja (zasilanie domu z PV i baterii),
  * `hold_standby` — wstrzymaj rozładowanie baterii (ochrona rezerwy Min SoC lub oszczędzanie baterii w taniej dolinie taryfowej),
  * `force_charge` — wymuszone ładowanie baterii z sieci (tania dolina cenowa / plan MPC),
  * `export_pv` — eksportuj nadwyżkę PV do sieci przy wysokiej cenie RCE (wstrzymaj ładowanie/rozładowanie baterii),
  * `force_discharge` — wymuszone rozładowanie baterii do sieci (arbitraż RCE, jeśli włączono).
* **Atrybuty `sensor.smart_storage_ems_zalecana_akcja`:**
  * `reason_code` — dokładny kod przyczyny (np. `import_guard`, `reserve_protection`, `cheap_valley_hold`, `pv_export_high_rce`, `mpc_force_charge`),
  * `target_power_w` — zalecana moc ładowania/rozładowania w Watach,
  * `dynamic_min_soc_pct` — bieżący próg rezerwy Min SoC (%).
* **`sensor.smart_storage_ems_moc_zadana`** — moc zadana z planu MPC [W].

---

## 3. Gotowy, generyczny przykład automatyzacji YAML

Poniższy szablon wystarczy wkleić do `automations.yaml` (lub edytora YAML w UI Home Assistant) i podmienić nazwy encji `select.moj_falownik_*` / `number.moj_falownik_*` na encje z integracji Twojego falownika (np. Huawei Solar, Fronius, Victron Modbus, SolarEdge, Growatt):

```yaml
alias: "Smart Storage EMS -> Mój Falownik (Generic YAML)"
description: "Przekłada decyzje sensor.smart_storage_ems_zalecana_akcja na sterowanie dowolnym falownikiem."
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
      akcja: "{{ states('sensor.smart_storage_ems_zalecana_akcja') }}"
      moc_w: "{{ state_attr('sensor.smart_storage_ems_zalecana_akcja', 'target_power_w') | int(0) | abs }}"
  - choose:
      # 1. Wymuszone ładowanie baterii z sieci (tania strefa / plan MPC)
      - conditions:
          - condition: template
            value_template: "{{ akcja == 'force_charge' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.moj_falownik_tryb_pracy
            data:
              option: force_charge
          - action: number.set_value
            target:
              entity_id: number.moj_falownik_moc_ladowania
            data:
              value: "{{ [500, moc_w] | max }}"

      # 2. Standby / Ochrona rezerwy Min SoC / Eksport PV w wysokim RCE
      - conditions:
          - condition: template
            value_template: "{{ akcja in ['hold_standby', 'export_pv'] }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.moj_falownik_tryb_pracy
            data:
              option: standby

      # 3. Wymuszony eksport z baterii (opcjonalny arbitraż RCE)
      - conditions:
          - condition: template
            value_template: "{{ akcja == 'force_discharge' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.moj_falownik_tryb_pracy
            data:
              option: force_discharge
          - action: number.set_value
            target:
              entity_id: number.moj_falownik_moc_rozladowania
            data:
              value: "{{ [500, moc_w] | max }}"

      # 4. Normalna autokonsumpcja (również przy zadziałaniu ImportGuard 2.0)
      - conditions:
          - condition: template
            value_template: "{{ akcja == 'self_consumption' }}"
        sequence:
          - action: select.select_option
            target:
              entity_id: select.moj_falownik_tryb_pracy
            data:
              option: self_use
```

> [!TIP]
> **Ochrona pamięci EEPROM / Flash falownika:** Jeśli Twój falownik zapisuje każdą zmianę mocy w pamięci EEPROM, usuń z sekcji `triggers` linię `sensor.smart_storage_ems_moc_zadana` (lub dodaj warunek zmiany mocy o co najmniej `300 W`), aby zapisywać rejestry wyłącznie przy realnej zmianie trybu pracy.

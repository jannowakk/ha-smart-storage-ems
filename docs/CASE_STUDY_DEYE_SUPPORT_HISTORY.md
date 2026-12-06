# Studium Przypadku & Baza Wiedzy Supportu: Deye Inverter + EMS

Niniejszy dokument stanowi kompendium diagnostyczne z rozwiązania problemu klienta z falownikiem Deye (grudzień 2026), u którego integracja Smart Storage EMS nie rozładowywała baterii na dom lub nie rozpoczynała ładowania.

---

## 1. Symptomy zgłoszone przez użytkownika
1. **Dom zasila się z sieci zamiast z baterii**, mimo że bateria ma energię (np. 50-80% SoC).
2. Magazyn nie podejmuje ładowania w zaplanowanym tanim oknie.
3. Parametr `number.deye_inverter_maximum_battery_discharge_current` spada do `0.0 A`.
4. Bateria stoi w miejscu, falownik nie reaguje na komendy integracji.

---

## 2. Zdiagnozowane przyczyny źródłowe

### A. Konflikt z integracją Deye Energy Manager (DEM)
- **Problem:** Użytkownik miał równolegle zainstalowaną integrację *Deye Energy Manager*. W konfiguracji EMS podpięto wirtualny switch DEM: `switch.deye_energy_manager_charge_profile_grid_charge` zamiast natywnego switcha Modbus falownika.
- **Konsekwencja:** DEM w tle cyklicznie wymuszał własne harmonogramy i po wyłączeniu resetował rejestry falownika do wartości domyślnych, blokując sterowanie przez EMS.
- **Rozwiązanie:** Całkowite wyłączenie / odinstalowanie Deye Energy Manager. Użycie wyłącznie natywnych encji integracji Modbus Deye (`switch.deye_inverter_battery_grid_charging`).

### B. Tryb HOLD: Legacy (0A) vs Time of Use SOC (EPS-Safe)
- **Problem:** W konfiguracji Deye w EMS wybrana była stara strategia HOLD: `Max Discharge Current = 0A (Legacy)`.
- **Konsekwencja:** Gdy EMS wchodził w tryb Standby (oszczędzanie energii na drogie godziny), skręcał prąd rozładowania do `0.0 A`. W przypadku zaniku zasilania sieciowego (blackout) funkcja EPS/zasilania awaryjnego była zablokowana lub dom gasł.
- **Rozwiązanie:** Przełączenie trybu HOLD w opcjach integracji na:
  `Time of Use SOC (EPS/LOAD Safe - Recommended)`
  oraz podpięcie encji `number.deye_time_of_use_soc_point_X`. W tym trybie prąd rozładowania zawsze pozostaje fabryczny (np. 80–100A), a blokada rozładowania odbywa się bezpiecznie przez podniesienie limitu ToU SoC do 100%.

### C. Błędnie skonfigurowany rejestr ToU SoC (100% na sztywno lub 6%)
- **Problem:** Użytkownik miał ustawione w falowniku (lub przez zbiorczy suwak `time_of_use_all_soc`) wartość `100%`.
- **Mechanizm działania Deye:** Wartość ToU SoC w falowniku Deye to **dolny próg rozładowania** w danym slocie. Falownik rozładowuje baterię na dom tylko wtedy, gdy `Bieżący SoC > ToU SoC`. Jeśli ToU SoC = 100%, falownik **nigdy** nie użyje baterii do zasilania domu i pobiera 100% z sieci.
- **Rozwiązanie:** Bazowe wartości ToU w Deye powinny być ustawione na dolny bufor (np. 20%). Podpięcie aktywnego slotu ToU pod EMS pozwala integracji dynamicznie sterować progiem:
  - Normalna praca (Self-consumption): ToU SoC = 20% (bateria zasila dom).
  - Standby / HOLD: ToU SoC = 100% (bateria czeka, zasilanie awaryjne EPS nadal aktywne).
  - Ładowanie z sieci: ToU SoC = cel ładowania (np. 80-100%) + Grid Charge ON.

---

## 3. Matryca zachowań w prawidłowej konfiguracji Deye

| Tryb EMS (`smart_storage_mode`) | ToU SoC | Grid Charge Switch | Prąd rozładowania | Źródło zasilania domu |
| :--- | :--- | :--- | :--- | :--- |
| **Self-consumption (Normalny)** | 20% (min SoC) | OFF | Nienaruszony (80-100A) | **Bateria / PV** (sieć = ~0W) |
| **Standby / HOLD (Oszczędzanie)**| 100% | OFF | Nienaruszony (80-100A) | **Sieć / PV** (bateria czeka) |
| **Charge from Grid (Ładowanie)** | Zadany cel (np. 80-100%) | ON | Nienaruszony (80-100A) | **Sieć** (zasila dom i ładuje magazyn) |

---

## 4. Kluczowe encje integracji Deye (Modbus) w Home Assistant

- Przełącznik ładowania z sieci: `switch.deye_inverter_battery_grid_charging`
- Aktywny slot ToU SoC: `number.deye_time_of_use_soc_point_X` (np. slot 1)
- Prąd ładowania baterii: `number.deye_inverter_battery_maximum_charge_current`
- Prąd rozładowania baterii: `number.deye_inverter_maximum_battery_discharge_current`
- Temperatura baterii: `sensor.deye_inverter_battery_temperature`

# Moduł 2: Falowniki i Warstwa Sprzętowa (Hardware Abstraction Layer)

Ten dokument opisuje fizyczną integrację, protokoły komunikacyjne, bezpieczeństwo sprzętowe oraz specyfikę obsługiwanych rodzin inwerterów hybrydowych w **Smart Storage EMS**.

---

## 1. Architektura HAL (Hardware Abstraction Layer)

Smart Storage EMS separuje matematyczny model optymalizacji od bezpośredniego sterowania falownikiem poprzez warstwę abstrakcji sprzętowej (HAL).

```
   [ Solver EMHASS / MPC Plan ]
                 │
                 ▼
    ┌─────────────────────────┐
    │    Smart Storage EMS    │
    │  (Koordynator / Guard)  │
    └────────────┬────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
 ┌─────────────┐   ┌─────────────┐   ┌───────────────────┐
 │  Deye HAL   │   │ GoodWe HAL  │   │ Generic Inverter  │
 └──────┬──────┘   └──────┬──────┘   └─────────┬─────────┘
        │                 │                    │
        ▼                 ▼                    ▼
 [Modbus / Solarman] [Natywne EMS]      [Encje Home Assistant]
```

---

## 2. Deye Hybrid (SG04LP3, SG05LP3, SG01HP3)

### 2.1. Fizyka slotów Time of Use (ToU)
W inwerterach hybrydowych Deye harmonogram pracy oparty jest na 6 programach czasowych (slotach ToU).
* **Definicja godziny:** Godzina podana w danym programie (np. `05:00`) w falownikach Deye jest **czasem ZAKOŃCZENIA** (punktem węzłowym przejścia) tego slotu, a nie czasem jego rozpoczęcia!
* **Przejście przez północ:** Slot rozpoczynający się o `21:00` i kończący o `01:00` (przejście przez północ) wymaga specjalnej obsługi w logice czasu, gdyż standardowy warunek `start <= now < end` dla takich godzin zawsze zwróci fałsz.
* **Encje sterujące w Solarman (SG0*LP3):**
  - Docelowy stan naładowania: `number.program_X_soc`
  - Tryb ładowania slotu: `select.program_X_charging` (`"Disabled"`, `"Grid"`, `"Generator"`, `"Both"`)
  - Limit mocy slotu: `number.program_X_power`

### 2.2. Bezpieczeństwo Zasilania Awaryjnego (LOAD / EPS) i tryb HOLD
W wielu instalacjach cały budynek lub obwody krytyczne podłączone są pod wyjście **LOAD (UPS/EPS)** inwertera Deye.
* **Błąd Legacy (0A):** Historyczne rozwiązania realizowały wstrzymanie rozładowania (HOLD) poprzez ustawienie rejestru `Max Discharge Current = 0A`. Przy takim ustawieniu, w razie zaniku zasilania z sieci (blackout), inwerter paraliżuje przetwornicę DC-AC i **odcina zasilanie obwodów LOAD**, doprowadzając do zgaśnięcia domu pomimo naładowanej baterii!
* **Wzorzec Smart Storage EMS (`tou_soc`):**
  - Prąd rozładowania pozostaje nienaruszony na nominale (np. 185–200 A).
  - W trybie HOLD docelowy parametr `program_X_soc` w aktywnym slocie ustawiany jest na 100%, a `program_X_charging` na `"Disabled"`.
  - Falownik nie rozładowuje baterii na sieć, ale w razie awarii zasilania wewnętrzny stycznik EPS w ułamku sekundy zasila budynek z pełną mocą magazynu.

---

## 3. Ochrona Pamięci Flash i EEPROM Falowników

### 3.1. Zagrożenie fizyczne
Mikrokontrolery sterujące inwerterów hybrydowych (m.in. Deye, FoxESS, Sofar Solar, SolaX, GoodWe) utrwalają rejestry robocze (parametry ToU, moce, docelowy SoC) w **nieulotnej pamięci Flash lub emulowanym EEPROM-ie**.
* Fizyczna trwałość komórek pamięci to z reguły **10 000 do 100 000 cykli kasowania/zapisu na sektor**.
* Naiwne skrypty zapisujące rejestry co 5 minut generują:
  $$12 \text{ zapisów/h} \times 24 \text{ h} = 288 \text{ zapisów/dobę} \approx 105 120 \text{ cykli rocznie!}$$
* Skutkuje to uszkodzeniem kości pamięci płyty głównej inwertera po 1–2 latach eksploatacji.

### 3.2. Rozwiązanie w Smart Storage EMS
1. **Cache i Delta Check:** Przed wysłaniem ramki Modbus system weryfikuje stan faktyczny rejestru. Jeśli żądana wartość nie różni się od obecnej, ramka zapisu jest odrzucana.
2. **Wear Leveling:** Twardy bufor minimalnego odstępu czasowego pomiędzy zmianami konfiguracji sprzętowej.

---

## 4. GoodWe (Serie ET, ES, EH)
* Sterowanie odbywa się poprzez natywne rejestry trybów EMS:
  - `battery_standby` (HOLD w taniej strefie)
  - `charge_battery` (wymuszone ładowanie z sieci)
  - `export_ac` (arbitrażowy eksport do sieci)
  - `auto` / `self_use` (autokonsumpcja w szczycie).

---

## 5. Generic Inverter (Uniwersalny Profil YAML / UI)
Dla falowników takich jak **Victron Energy (MultiPlus/ESS)**, **Huawei (LUNA)**, **Sofar**, **Hoymiles** czy mikroinstalacji balkonowych (**Zendure**):
* Użytkownik wskazuje w Home Assistant gotowe encje sterujące (przełącznik ładowania, zadana moc, docelowy SoC).
* Smart Storage EMS traktuje je jako zunifikowany interfejs wykonawczy, realizując pełną logikę predykcyjną MPC bez konieczności dedykowanego drivera.

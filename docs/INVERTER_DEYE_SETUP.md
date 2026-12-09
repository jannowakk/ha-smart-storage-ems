# 🔌 Konfiguracja falowników Deye / SunSynk w Smart Storage EMS

<p align="center">
  <strong>🇵🇱 Polski</strong> &nbsp;|&nbsp; <a href="INVERTER_DEYE_SETUP_EN.md">🇬🇧 English</a>
</p>

Przewodnik przedstawia konfigurację i mapowanie encji dla hybrydowych falowników **Deye** (np. serie **SUN-SG01/03/04/05**, wersje 1-fazowe oraz 3-fazowe LP3/HP3) oraz bliźniaczych jednostek **SunSynk** i **Sol-Ark**.

---

## ⚡ Rekomendowane połączenie: ESPHome (Modbus RTU / RS485)

Do stabilnego i bezpiecznego sterowania pracą magazynu energii przez system EMS **bezwzględnie rekomendujemy bezpośrednie połączenie kablowe po magistrali RS485 (Modbus RTU)** za pośrednictwem modułu ESP32 z oprogramowaniem [Lewa-Reka/esphome-deye-inverter](https://github.com/Lewa-Reka/esphome-deye-inverter).

### Dlaczego ESPHome (Lewa-Ręka), a nie fabryczny Solarman Stick?
1. **Pętla czasu rzeczywistego (<50 ms):** Strażnik Importu (*Zero Import Guard*) natychmiast blokuje pobór drogiej energii z sieci.
2. **Niezawodność zapisu:** Fizyczny Modbus eliminuje zjawisko gubienia ramek, limitów zapytań (rate-limiting) i lagów sieciowych typowych dla dongli Wi-Fi.
3. **Natywne encje Home Assistant:** Projekt Lewa-Ręka udostępnia gotowe, bezpośrednie encje sterujące typu `select`, `switch` i `number` bez konieczności rzeźbienia własnych definicji YAML.

> [!NOTE]
> **Uwaga dot. integracji Solarman:** Choć rejestry Modbus w falowniku Deye są identyczne, fabryczny stick Wi-Fi Solarman komunikuje się przez protokół UDP/chmurę z zauważalnym opóźnieniem. Jeśli korzystasz z Solarmana, upewnij się, że Twój plik definicji falownika udostępnia encje do zapisu rejestrów w Home Assistant.

---

## 📋 Tabela mapowania encji krok po kroku

Po wybraniu w Smart Storage EMS typu inwertera **`Deye / SunSynk / Sol-Ark [BETA]`**, konfigurator prowadzi Cię przez dwa intuicyjne ekrany:

### KROK 1/2: Podstawowe sensory instalacji domowej

W pierwszym kroku wskazujesz standardowe sensory pomiarowe w Home Assistant:

| Pole w Smart Storage EMS | Encja z projektu Lewa-Ręka (ESPHome) | Jednostka / Typ | Rola w systemie |
| :--- | :--- | :---: | :--- |
| **Typ falownika** | **`Deye / SunSynk / Sol-Ark [BETA]`** | — | Wybór dedykowanego sterownika Inverter HAL |
| **Sensor poziomu naładowania (SoC)** | `sensor.deye_inverter_battery_soc` | `%` | Bieżący poziom naładowania akumulatora |
| **Sensor mocy baterii** | `sensor.deye_inverter_battery_power` | `W` | Chwilowa moc ładowania/rozładowania baterii |
| **Sensor aktualnej produkcji PV** | `sensor.deye_inverter_total_pv_power` | `W` | Łączna moc generowana przez stringi PV |
| **Sensor zużycia domu (House Load)** | `sensor.deye_inverter_load_total_power` | `W` | Całkowity pobór mocy przez urządzenia domowe |
| **Sensor poboru mocy z sieci (Import)** | `sensor.deye_inverter_grid_import_power` *(lub licznik)* | `W` | Pobór z sieci używany przez Strażnika Importu |
| **Sensor trybu Off-Grid (opcjonalnie)** | `binary_sensor.deye_inverter_grid_status` (odwrócony) | `binary_sensor` | Bezpiecznik: zamraża rozkazy zapisu przy zaniku sieci |

---

### KROK 2/2: Regulatory i parametry wykonawcze Deye

W drugim kroku konfiguratora wyświetlane są **wyłącznie dedykowane pola dla Deye** (żadne obce rejestry z innych falowników się nie pojawią):

| Pole w Smart Storage EMS | Encja z projektu Lewa-Ręka (ESPHome) | Rola w automatyzacji EMS |
| :--- | :--- | :--- |
| **Deye: Tryb pracy falownika (Work Mode)** | `select.deye_inverter_system_work_mode` | Płynne przełączanie między **`Zero Export to Load`** (autokonsumpcja z baterii) a **`Selling First`** (arbitraż cenowy / sprzedaż do sieci). |
| **Deye: Przełącznik ładowania z sieci** | `switch.deye_inverter_battery_grid_charging` | Aktywacja wymuszonego ładowania z sieci w tanich dolinach taryfowych (np. nocna strefa G13 / ujemne ceny RCE). |
| **Deye: Przełącznik sprzedaży energii** | `switch.deye_inverter_solar_sell` | Odblokowanie eksportu energii do sieci w godzinach drogiego szczytu. |
| **Deye: Limit prądu ładowania (A)** | `number.deye_inverter_maximum_battery_charge_current` | Sterownik przelicza zadaną moc w Watach z optymalizatora EMHASS na prąd w Amperach ($I = P / U$) i bezpiecznie ogranicza prąd ładowarki. |
| **Deye: Limit prądu rozładowania (A)** | `number.deye_inverter_maximum_battery_discharge_current` | Regulacja mocy rozładowania (w trybie Legacy używane też do zamrożenia `0 A`; dla domów na LOAD używaj strategii `ToU SOC` poniżej). |
| **Deye: Strategia HOLD (Standby)** | **`Time of Use SOC (EPS/LOAD Safe)`** *(rekomendowana)* | Zamraża baterię przez podniesienie progu ToU SOC do `100%` przy wyłączonym `Grid Charge`, **bez ruszania `Max Discharge Current`** — pełne bezpieczeństwo EPS/LOAD przy zaniku sieci. |
| **Deye: Encja docelowego SOC w Time of Use** | `number.deye_time_of_use_soc_point_1` *(lub aktywny slot)* | Wymagana dla strategii `Time of Use SOC`. Przy wyjściu z HOLD przywraca aktualny próg `dynamic_min_soc` (np. `20%` latem, `50%` zimą). |
| **Deye: Jawne limity prądowe (`Max Discharge` / `Max Grid Charge`)** | np. `100` / `200` A | Odporne na restart HA limity prądu rozładowania i ładowania z sieci (chroni przed nadpisaniem atrybutem `max`, np. `350 A`). |
| **Deye: Sensor napięcia baterii (V)** | `sensor.deye_inverter_battery_voltage` | Wykorzystywany do dynamicznego przeliczania mocy na ampery ($W \leftrightarrow A$) w locie. |
| **Deye: Napięcie nominalne baterii** | Wartość domyślna: **`51.2`** | Parametr rezerwowy dla baterii niskonapięciowych (48V / 51.2V LFP), używany w przypadku braku odczytu sensora. |

---

## ✅ Checklista przed uruchomieniem i szybka diagnostyka

Zanim przełączysz integrację z **Trybu Obserwatora** na aktywne sterowanie (lub przed zgłoszeniem problemu), zweryfikuj poniższe 7 punktów:

1. **Topologia okablowania (`System Work Mode`):** cały dom na **LOAD** → **`Zero Export to Load`**; dom po stronie **GRID** z przekładnikami CT → **`Zero Export to CT`** (`Energy Pattern = Load First`).
2. **Tabela `Time of Use` (ToU) na falowniku:** checkbox **`Time of Use` musi być zaznaczony (`ON`)** (odznaczony ToU w `Zero Export` często blokuje rozładowanie baterii na dom). W aktywnych slotach ustaw bazowo `SOC = 20%` (Deye rozładowuje tylko gdy `bieżący SoC > ToU SoC`), `Power > 0 W` i odznaczony `Grid Charge`.
3. **Brak konfliktów w HA:** wyłącz/odinstaluj równoległe integracje sterujące Deye (np. *Deye Energy Manager*) oraz stare automatyzacje nadpisujące rejestry Modbus.
4. **Strategia HOLD dla domów na LOAD:** używaj wyłącznie **`Time of Use SOC`** z podpiętą encją `deye_number_tou_soc` (od `v1.5.7` brak tej encji uruchamia `Safety Halt` zamiast fallbacku na `0 A`). Sprawdź też, czy sam BMS nie ogranicza `BMS Discharge Current Limit` do `0 A`.
5. **Odwrócona logika Off-Grid:** jeśli podpinasz `binary_sensor.*_ac_grid_relay` / `grid_status` (`ON` = sieć obecna), zaznacz opcję **Odwróć logikę sensora Off-Grid**.
6. **EMHASS:** potwierdź `set_use_battery: true` i obecność `sensor.p_batt_forecast`.
7. **Dolny limit SoC w TOU (`Low Battery`):** firmware falowników Deye nie pozwala ustawić w żadnym oknie `Time of Use` (ToU) wartości SoC niższej niż parametr **`Low Battery`** w sekcji **`Battery Settings`**. Jeśli w Smart Storage EMS ustawisz np. `min_soc = 20%`, a w falowniku masz `Low Battery = 40%`, falownik odrzuci lub przytnie zapis do `40%` (co może też wywołać błąd weryfikacji odczytu). Obniż najpierw **`Low Battery`** w `Battery Settings` co najmniej do poziomu najniższego planowanego `min_soc`.

> [!TIP]
> Szczegółową analizę najczęstszych przypadków wsparcia Deye znajdziesz w [CASE_STUDY_DEYE_SUPPORT_HISTORY.md](CASE_STUDY_DEYE_SUPPORT_HISTORY.md). Zgłaszając problem na GitHubie lub grupie, dołącz: wersję EMS, typ połączenia (ESPHome vs Solarman), topologię (`LOAD` vs `GRID/CT`), screen **System Work Mode + Time of Use** oraz screen **karty diagnostycznej EMS** + stany `Work Mode`, `Grid Charge`, `Max Discharge Current`, `ToU SOC`.

---

## 🛡️ Ochrona pamięci falownika (Zero-Wear Protection)

Falowniki hybrydowe Deye zapisują wybrane nastawy w pamięci trwałej (EEPROM / Flash). Zbyt częste wysyłanie rozkazów zapisu (np. co 30 sekund) mogłoby doprowadzić do przedwczesnego zużycia kości pamięci.

Sterownik **Smart Storage EMS** posiada wbudowaną warstwę ochronną dla Deye:
1. **Dynamiczny Deadband (Histereza prądu):** Zmiany limitów prądu ładowania/rozładowania są wysyłane do inwertera tylko wtedy, gdy różnica przekracza próg histerezy (domyślnie min. `2.0 A`).
2. **Weryfikacja stanu przed zapisem (Readback check):** Jeśli rejestr w falowniku ma już żądaną wartość (np. tryb pracy lub załączony przełącznik ładowania), polecenie zapisu jest całkowicie pomijane.
3. **Trwały licznik operacji:** W encjach diagnostycznych integracji możesz śledzić rzeczywistą liczbę zapisów do inwertera, która przetrwa nawet restarty Home Assistant.

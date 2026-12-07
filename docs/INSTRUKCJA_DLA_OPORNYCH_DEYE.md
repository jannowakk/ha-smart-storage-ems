# 👴 Prosta Instrukcja Krok po Kroku: Deye + Smart Storage EMS

<p align="center">
  <strong>🇵🇱 Polski</strong> &nbsp;|&nbsp; <a href="INVERTER_DEYE_BEGINNER_GUIDE_EN.md">🇬🇧 English</a>
</p>

<p align="center">
  <strong>Przewodnik dla każdego – instalacja i konfiguracja bez żargonu informatycznego.</strong>
</p>

Jeśli nie lubisz skomplikowanych pojęć, ten poradnik przeprowadzi Cię przez konfigurację magazynu energii z falownikiem **Deye** (oraz SunSynk / Sol-Ark) w 4 prostych krokach.

---

## 🛑 Co musisz mieć gotowe przed rozpoczęciem?

Zanim klikniesz cokolwiek w Home Assistant, upewnij się, że:
1. **Twój falownik Deye jest widoczny w Home Assistant** (np. przez kabelek RS485 / ESPHome Lewa-Ręka lub Solarman — jeśli jeszcze go nie masz w HA, zobacz **KROK 0** poniżej).
2. **Dodatek EMHASS jest zainstalowany i uruchomiony** z ustawieniem **`set_use_battery: true`** (zgodnie z [Instrukcją Instalacji EMHASS](HOWTO_INSTALL_EMHASS.md)).
3. **Wyłączyłeś inne integracje sterujące falownikiem** (np. *Deye Energy Manager* lub stare automatyzacje HA) — inaczej będą w tle nadpisywać nastawy Deye.

---

## ✅ Checklista startowa Deye (sprawdź zanim zaczniesz / zanim napiszesz po pomoc)

90% problemów przy pierwszym uruchomieniu Deye to jedno z poniższych 7 ustawień w samym falowniku albo konflikt w HA:

1. **Okablowanie i `System Work Mode`:**
   - Cały dom na wyjściu **LOAD** → ustaw **`Zero Export to Load`** i `Load First`. Nie przełączaj na `Zero Export to CT` bez podpiętych i skalibrowanych przekładników CT (inaczej Deye pokaże ujemne zużycie).
   - Dom po stronie **GRID** (z przekładnikami CT na przyłączu) → ustaw **`Zero Export to CT`** i `Load First`.
2. **Tabela `Time of Use` (ToU) na falowniku Deye:**
   - Zaznacz checkbox **`Time of Use` (ON)** — odznaczony ToU w trybach Zero Export często sprawia, że Deye traktuje baterię wyłącznie jako UPS na zanik sieci i nie rozładowuje jej na dom.
   - W aktywnych slotach ustaw bazowo: **SOC = `20%`** (nie `100%`! Deye rozładowuje baterię tylko gdy `bieżący SoC > ToU SoC`), **Power > 0 W** oraz **odznaczony `Grid Charge`**.
3. **Zero konfliktów w HA:**
   - Wyłącz / odinstaluj *Deye Energy Manager* oraz stare automatyzacje sterujące Deye. W Smart Storage EMS podpinaj wyłącznie natywne encje falownika (ESPHome RS485 lub Solarman).
4. **Strategia HOLD i limity prądowe w EMS:**
   - Jeśli masz dom na wyjściu **LOAD**, wybierz strategię HOLD **`Time of Use SOC (EPS/LOAD Safe)`** i obowiązkowo podepnij encję docelowego SOC (np. `number.deye_time_of_use_soc_point_1`).
   - Wpisz jawnie swoje limity prądowe (`Max Discharge Current` i `Max Grid Charge Current`, np. `100 A` / `200 A`).
   - Jeśli bateria nie zasila domu, sprawdź czy `Max Discharge Current` nie wisi na `0 A` oraz czy sam BMS nie obciął `BMS Discharge Current Limit` do `0 A`.
5. **Sensor Off-Grid (`ac_grid_relay` / `grid_status`):**
   - W Deye przekaźnik sieciowy ma stan `ON`, gdy sieć **jest** obecna. Jeśli go podpinasz, zaznacz **„Odwróć logikę sensora Off-Grid”** (na start możesz zostawić to pole puste).
6. **EMHASS (`set_use_battery: true`):**
   - Sprawdź, czy w HA pojawia się encja `sensor.p_batt_forecast`.
7. **Pierwsze 24h w Trybie Obserwatora (Dry-Run):**
   - Nowe instalacje od `v1.5.7` startują w Trybie Obserwatora. Najpierw zweryfikuj plan na karcie wykresów. Pamiętaj, że w trybie **Standby** (tania strefa / poniżej zimowego `Min SoC`) bateria **celowo** nie zasila domu.

> [!NOTE]
> **Nadal nie działa? Zanim zapytasz na grupie / GitHubie, przygotuj komplet 4 rzeczy (bez tego nie da się pomóc bez zgadywania):**
> 1. Wersja Smart Storage EMS + typ połączenia z Deye (**ESPHome RS485** czy **Solarman Wi-Fi**).
> 2. Gdzie jest podpięty dom (**LOAD** czy **GRID/CT**).
> 3. Zrzut ekranu z falownika / aplikacji: **System Work Mode** + **tabela Time of Use**.
> 4. Zrzut ekranu z HA: **karta diagnostyczna Smart Storage EMS** + aktualne stany 4 encji Deye (`Work Mode`, `Grid Charge`, `Max Discharge Current`, `ToU SOC`).

---

## 🔌 KROK 0: Nie masz jeszcze Deye w Home Assistant? (2 proste sposoby)

Zanim skonfigurujesz Smart Storage EMS, Home Assistant musi „widzieć” Twój falownik. Jeśli dopiero zaczynasz, wybierz jedną z dwóch dróg:

### Opcja A — Na start bez kabli i zakupów (fabryczny stick Wi-Fi Solarman)
Dobra na szybki test i **Tryb Obserwatora** (0 zł, ok. 10 minut):
1. W ustawieniach swojego routera zarezerwuj **stały adres IP** dla fabrycznego sticka Wi-Fi wpiętego w Deye.
2. W Home Assistant wejdź w **Katalog społeczności (Marketplace)** i zainstaluj integrację **`Solarman`** (`davidrapan/ha-solarman` — obsługuje zarówno odczyt, jak i zapis rejestrów).
3. Wejdź w **Ustawienia → Urządzenia oraz usługi → Dodaj integrację → Solarman**, wpisz lokalne IP sticka oraz **numer seryjny loggera (SN)** z naklejki na obudowie i wybierz model swojego Deye.
4. Po chwili w Home Assistant pojawią się sensory i przełączniki falownika. *(Uwaga: stick Wi-Fi odświeża dane co kilka–kilkanaście sekund i przy słabym zasięgu Wi-Fi może czasem gubić komendy zapisu — do docelowego sterowania 24/7 lepsza jest Opcja B.)*

### Opcja B — Docelowa pod EMS (stabilnie po kablu, bez lutowania)
Złoty standard dla automatycznego sterowania magazynem (czas reakcji <50 ms, zero lagów i zero chmury):
1. Kup gotowy moduł **ESP32 + RS485** z zarobioną wtyczką **RJ45** i wgranym oprogramowaniem [Lewa-Reka/esphome-deye-inverter](https://github.com/Lewa-Reka/esphome-deye-inverter) (nie musisz nic lutować ani programować).
2. Na ekranie falownika Deye sprawdź w ustawieniach zaawansowanych (*Advanced Function → Modbus*), czy ustawiony jest tryb **Slave** i adres **01**.
3. Wepnij wtyczkę RJ45 w port **Modbus / RS485** falownika, podłącz zasilanie USB i połącz moduł z domowym Wi-Fi.
4. Home Assistant automatycznie wykryje nowe urządzenie **ESPHome** i utworzy komplet gotowych encji pasujących 1:1 do przykładów poniżej.

---

## 🧭 Formularz Krok po Kroku (Co wpisać w puste pola?)

W Home Assistant wejdź w:
**Ustawienia** ➔ **Urządzenia oraz usługi** ➔ **Dodaj integrację** ➔ wpisz **Smart Storage EMS**.

Zobaczysz 4 kolejne ekrany (kroki). Poniżej masz ściągę do każdego pola.

---

### KROK 1: Podstawowe czujniki Twojego domu i magazynu

Na tym ekranie wskazujesz czujniki, które mierzą prąd w Twoim domu.

1. **Typ falownika:**
   - Wybierz z listy rozwijanej: **`Deye / SunSynk / Sol-Ark [BETA]`**.
2. **Sensor poziomu naładowania baterii (SoC):**
   - Wybierz czujnik pokazujący procent naładowania akumulatora (z jednostką `%`).
   - *Przykład dla ESPHome:* `sensor.deye_inverter_battery_soc`
3. **Sensor mocy baterii:**
   - Czujnik chwilowej mocy akumulatora w Watach (`W`).
   - *Przykład:* `sensor.deye_inverter_battery_power`
4. **Sensor aktualnej produkcji PV:**
   - Czujnik łącznej mocy paneli słonecznych na dachu w Watach (`W`).
   - *Przykład:* `sensor.deye_inverter_total_pv_power`
5. **Sensor zużycia domu (House Load):**
   - Czujnik ile energii zużywa w tej sekundzie Twój dom (lodówka, pralka, światło) w Watach (`W`).
   - *Przykład:* `sensor.deye_inverter_load_total_power`
6. **Sensor poboru mocy z sieci (Import):**
   - ⚠️ **NAJWAŻNIEJSZE POLE:** Wybierz czujnik **chwilowej mocy pobieranej ze słupa w Watach [W]** (musi rosnąć, gdy bierzesz prąd z sieci).
   - ❌ **Czego tu NIE wolno wpisywać:** Nigdy nie wybieraj licznika sumarycznego zużycia w **kWh**!
   - *Przykład:* `sensor.deye_inverter_grid_import_power` (lub z dedykowanego licznika energii w rozdzielnicy).
7. **Sensor trybu Off-Grid (opcjonalny):**
   - Jeśli nie wiesz, co to jest – **zostaw to pole puste**.
   - Jeśli podpinasz w Deye przekaźnik sieciowy (np. `binary_sensor.*_ac_grid_relay`, gdzie stan `ON` oznacza, że sieć **jest**), zaznacz zaraz pod nim opcję **„Odwróć logikę sensora Off-Grid”** – wtedy EMS zapauzuje sterowanie dopiero przy faktycznym zaniku sieci.
8. **Włącz encję licznika zapisów falownika:**
   - Zostaw włączone (zaznaczone). Będzie liczyć, ile razy system zmienił nastawy w inwerterze.

Kliknij **Zatwierdź** (przejdź do Kroku 2).

---

### KROK 2: Przyciski i pokrętła falownika Deye

W tym kroku wskazujesz elementy, którymi Smart Storage EMS może sterować pracą baterii.

> [!TIP]
> **Tryb bezpiecznego podglądu (Obserwator):** Jeśli na początku chcesz tylko patrzeć na wykresy i sprawdzić, co system proponuje, **zostaw wszystkie poniższe pola puste**! Gdy będziesz gotowy na automatyczne sterowanie, uzupełnisz je w opcjach.

1. **Deye: Tryb pracy falownika (Work Mode):**
   - Wybierz przełącznik trybu pracy Deye.
   - *Przykład:* `select.deye_inverter_system_work_mode`
   - *Rola:* Przełącza inwerter między zasilaniem domu z baterii (`Zero Export to Load`) a sprzedażą prądu (`Selling First`).
2. **Deye: Przełącznik ładowania z sieci (Grid Charge):**
   - Wybierz włącznik ładowania akumulatora z gniazdka.
   - *Przykład:* `switch.deye_inverter_battery_grid_charging`
3. **Deye: Przełącznik sprzedaży energii (Solar Sell):**
   - Wybierz włącznik sprzedaży prądu do sieci.
   - *Przykład:* `switch.deye_inverter_solar_sell`
4. **Deye: Limit prądu ładowania (A):**
   - Suwak/liczba określająca maksymalny prąd ładowania baterii w Amperach.
   - *Przykład:* `number.deye_inverter_maximum_battery_charge_current`
5. **Deye: Limit prądu rozładowania (A):**
   - Suwak/liczba określająca maksymalny prąd rozładowania w Amperach.
   - *Przykład:* `number.deye_inverter_maximum_battery_discharge_current`
6. **Deye: Strategia HOLD (Standby):**
   - Wybierz **`Time of Use SOC (EPS/LOAD Safe - Recommended)`** — zamraża baterię podnosząc próg ToU SOC do `100%`, **nie ruszając prądu rozładowania**, dzięki czemu przy zaniku sieci zasilanie awaryjne LOAD/EPS działa bez przerwy.
   - *Wymagane pole poniżej:* **Deye: Encja docelowego SOC w Time of Use** (np. `number.deye_time_of_use_soc_point_1`).
7. **Deye: Jawne limity prądowe (`Max Discharge` / `Max Grid Charge`):**
   - Wpisz swoje bezpieczne limity w Amperach (np. `100` lub `200`), żeby po restarcie HA integracja zawsze przywracała dokładnie Twoją wartość zamiast fabrycznego maksimum falownika.
8. **Deye: Sensor napięcia baterii (V):**
   - Czujnik napięcia baterii w Woltach.
   - *Przykład:* `sensor.deye_inverter_battery_voltage`
9. **Deye: Napięcie nominalne baterii:**
   - Wpisz napięcie znamionowe swojego akumulatora (dla typowych magazynów 48V/51.2V LFP wpisz **`51.2`**).

Kliknij **Zatwierdź** (przejdź do Kroku 3).

---

### KROK 3: Połączenie z silnikiem EMHASS

1. **Adres URL EMHASS:**
   - Wpisz: `http://localhost:5000` (domyślny adres dodatku).
2. **Token API:**
   - Jeśli używasz oficjalnego dodatku w Home Assistant bez hasła – **zostaw puste**.
3. **Horyzont planowania (kroki):**
   - Wpisz: **`96`** (oznacza 48 godzin w przód co 30 minut).
4. **Funkcja kosztu:**
   - Wybierz: **`Automatyczny (Zima: cost, Lato: self-consumption, Szpila RCE: profit)`**.

Kliknij **Zatwierdź** (przejdź do Kroku 4).

---

### KROK 4: Taryfy i Ceny Energii

1. **Model cen zakupu (Taryfa):**
   - Wybierz swoją taryfę domową:
     - Jeśli masz Tauron G13 ➔ wybierz **`Taryfa G13`** (lub `G13s` jeśli masz taryfę sezonową).
     - Jeśli masz taryfę weekendową ➔ wybierz **`Taryfa G12w`**.
     - Jeśli masz stałą cenę przez całą dobę ➔ wybierz **`Taryfa G11`**.
2. **Ceny stref (np. T1, T2, T3):**
   - Wpisz swoje aktualne stawki brutto w zł/kWh (np. `0.62`, `0.90`, `1.49`).
3. **Model cen sprzedaży (Eksport):**
   - Wybierz **`Oficjalne API PSE S.A. (RCE-PLN)`** – integracja sama pobierze oficjalne giełdowe ceny energii bez żadnych dodatkowych czujników!
4. **Mnożnik cen PSE RCE:**
   - Jeśli rozliczasz się w Net-Billingu z podatkiem VAT, zostaw **`1.23`**.
5. **Własne sensory (Wektory 48h):**
   - ⚠️ **ZŁOTA ZASADA:** Wszystkie pola zaczynające się od słowa *„Własny sensor...”* **ZOSTAW PUSTE**! Integracja ma wbudowaną pełną automatykę, która sama wszystko obliczy.

Kliknij **Zatwierdź** – gotowe! Integracja jest w pełni skonfigurowana.

---

## ❓ Najczęstsze pytania i wątpliwości (FAQ)

### 1. Skąd mam wiedzieć, czy wszystko działa?
Wejdź na pulpit Home Assistant – pojawi się nowa karta wykresu **Smart Storage EMS**. Po paru minutach (po pierwszym przeliczeniu optymalizatora) zobaczysz kolorowy plan ładowania i rozładowania baterii na najbliższe 48 godzin.

### 2. Dlaczego w nocy moja bateria nie zasila domu?
Jeśli masz taryfę nocną (np. G12w lub G13), system specjalnie zamraża baterię (**tryb Standby**), bo w nocy prąd ze słupa jest tani. Magazyn jest oszczędzany na drogi szczyt poranny i popołudniowy.

### 3. Co jeśli chcę zmienić stawkę za prąd?
W każdej chwili wejdź w:
**Ustawienia** ➔ **Urządzenia oraz usługi** ➔ **Smart Storage EMS** ➔ kliknij **Konfiguruj**. Zobaczysz okienko opcji, w którym możesz poprawić dowolną cyfrę.

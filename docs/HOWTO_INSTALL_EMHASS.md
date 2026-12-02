# Kompletny Poradnik Krok po Kroku: Instalacja i Konfiguracja Dodatku EMHASS w Home Assistant

Bogato ilustrowany przewodnik instalacji oficjalnego dodatku **EMHASS (Energy Management for Home Assistant)** – zaawansowanego matematycznego silnika optymalizacyjnego (solvera liniowego MILP), który stanowi mózg analityczny dla integracji **Smart Storage EMS**.

---

## Spis Treści
1. [Dlaczego EMHASS jest potrzebny?](#1-dlaczego-emhass-jest-potrzebny)
2. [Część I: Dodanie oficjalnego repozytorium dodatku do Home Assistant](#część-i-dodanie-oficjalnego-repozytorium-dodatku-do-home-assistant)
3. [Część II: Instalacja i uruchomienie dodatku w Home Assistant](#część-ii-instalacja-i-uruchomienie-dodatku-w-home-assistant)
4. [Część III: Kluczowa konfiguracja parametrów pod Smart Storage EMS](#część-iii-kluczowa-konfiguracja-parametrów-pod-smart-storage-ems)
5. [Część IV: Pobranie API Token i połączenie ze Smart Storage EMS](#część-iv-pobranie-api-token-i-połączenie-ze-smart-storage-ems)
6. [Część V: Weryfikacja poprawności działania w logach](#część-v-weryfikacja-poprawności-działania-w-logach)

---

## 1. Dlaczego EMHASS jest potrzebny?

Podczas gdy większość prostych automatyzacji opiera się na sztywnych godzinach (np. „ładuj w nocy o 02:00”), **Smart Storage EMS** korzysta z zaawansowanego solvera programowania liniowego (**EMHASS**). 

EMHASS działa lokalnie w Twojej sieci domowej jako oficjalny dodatek (Add-on) w Home Assistant OS:
* **Analizuje prognozę pogody i słońca na 48 godzin w przód** (Solcast, Open-Meteo).
* **Zestawia godzinowe ceny zakupu i sprzedaży energii** (taryfy G12w, G13, ceny dynamiczne RCE z PSE).
* **Bierze pod uwagę profil zużycia Twojego domu** (analizator P85).
* **Znajduje globalne optimum kosztowe** – wylicza idealną trajektorię poziomu naładowania baterii (SoC) i podaje dokładnie, kiedy ładować z sieci, kiedy trzymać czuwanie, a kiedy zasilać dom z magazynu.

Instalacja dodatku jest jednorazowa i zajmuje około 5 minut.

---

## Część I: Dodanie oficjalnego repozytorium dodatku do Home Assistant

Oficjalny dodatek EMHASS jest rozwijany w repozytorium GitHub przez twórcę projektu:
`https://github.com/davidusb-geek/emhass-add-on`

![Krok 1 - Repozytorium GitHub EMHASS Add-on](images/emhass/01-github-emhass-repo.png)

---

### Krok 1: Automatyczne dodanie przez My Home Assistant
Najprostszą metodą instalacji jest skorzystanie z oficjalnego przycisku instalacyjnego w repozytorium:

1. W sekcji *Installation* na stronie repozytorium kliknij niebieski przycisk: **ADD APP REPOSITORY TO MY HA**.

![Krok 2 - Przycisk instalacyjny w repozytorium](images/emhass/02-github-install-buttons.png)

2. Jeśli strona *My Home Assistant* zapyta o adres Twojego serwera, wpisz adres IP swojego Home Assistanta (np. `http://192.168.1.100:8123` lub `http://homeassistant.local:8123`) i kliknij **Save**.

![Krok 3 - Wpisanie adresu instancji Home Assistant](images/emhass/03-my-ha-enter-url.png)

3. Kliknij niebieski przycisk **Open link**, aby otworzyć sklep z dodatkami bezpośrednio w Twoim systemie Home Assistant:

![Krok 4 - Otwarcie linku w Home Assistant](images/emhass/04-my-ha-open-link.png)

4. W Home Assistant pojawi się okienko potwierdzenia: *„Czy chcesz dodać repozytorium aplikacji https://github.com/davidusb-geek/emhass-add-on?”*. Kliknij niebieski przycisk **Dodaj (Utwórz)**:

![Krok 5 - Potwierdzenie dodania repozytorium](images/emhass/05-ha-confirm-add-repository.png)

*(Alternatywna metoda ręczna: W Home Assistant przejdź do: Ustawienia -> Aplikacje (Dodatki) -> Sklep z dodatkami -> Trzy kropki w prawym górnym rogu -> Repozytoria -> Wklej URL `https://github.com/davidusb-geek/emhass-add-on` i kliknij Dodaj).*

---

## Część II: Instalacja i uruchomienie dodatku w Home Assistant

### Krok 2: Znalezienie i instalacja EMHASS w sklepie
Po dodaniu repozytorium na liście Sklepu z dodatkami pojawi się nowa kategoria:
**EMHASS Add-on Energy Management for Home Assistant**.

Kliknij w kafelek **EMHASS**:

![Krok 6 - Kategoria EMHASS w Sklepie z dodatkami](images/emhass/06-addon-store-emhass-card.png)

Na karcie produktu kliknij niebieski przycisk **Zainstaluj (Install)**:

![Krok 7 - Przycisk Zainstaluj na karcie EMHASS](images/emhass/07-addon-emhass-install-button.png)

Pobieranie i kompilacja obrazu kontenera potrwa od 1 do 3 minut w zależności od prędkości procesora i łącza internetowego.

---

### Krok 3: Zalecane przełączniki i pierwsze uruchomienie
Po zakończeniu instalacji zobaczysz panel sterowania dodatku:

![Krok 8 - Panel dodatku po instalacji](images/emhass/08-addon-emhass-installed.png)

W prawej kolumnie *Sterowanie* włącz następujące przełączniki:
* **Uruchamianie przy starcie:** `WŁĄCZONE` (dodatek wystartuje automatycznie po restarcie systemu).
* **Watchdog:** `WŁĄCZONE` (w razie awarii Home Assistant automatycznie wznowi pracę kontenera).
* **Automatyczna aktualizacja:** `WŁĄCZONE` (zalecane dla poprawek bezpieczeństwa).
* **Pokaż na pasku bocznym:** `WŁĄCZONE` (doda wygodny skrót do EMHASS w lewym menu Home Assistanta).

Następnie kliknij niebieski przycisk **Uruchom (Start)**:

![Krok 9 - Włączenie przełączników i kliknięcie Uruchom](images/emhass/09-addon-emhass-switches-and-start.png)

Po chwili status zmieni się na zielony: **Uruchomiono**, a w lewym menu bocznym pojawi się ikona **EMHASS**:

![Krok 10 - Dodatek uruchomiony i widoczny na pasku bocznym](images/emhass/10-addon-emhass-running-sidebar.png)

---

## Część III: Kluczowa konfiguracja parametrów pod Smart Storage EMS

Kliknij w ikonę **EMHASS** na lewym pasku bocznym lub kliknij **Otwórz interfejs użytkownika** na karcie dodatku. Otworzy się panel konfiguracyjny solvera:

![Krok 11 - Pulpit konfiguracyjny EMHASS Configuration](images/emhass/11-emhass-ui-config-dashboard.png)

Aby solver poprawnie współpracował ze Smart Storage EMS i uwzględniał parametry Twojego magazynu energii, należy ustawić 5 kluczowych parametrów.

Możesz to zrobić klikając w przycisk **YAML Box** w prawym górnym rogu lub edytując poszczególne pola formularza:

---

### 1. Włączenie optymalizacji baterii (`set_use_battery`)
Domyślnie EMHASS ma wyłączoną obsługę magazynu energii. 
Znajdź parametr `set_use_battery` i zmień jego wartość z `false` na **`true`**:

![Krok 12 - Parametr set_use_battery ustawiony na true](images/emhass/12-emhass-param-set-use-battery.png)

```json
"set_use_battery": true,
```

---

### 2. Krok czasowy optymalizacji (`optimization_time_step`)
Zmień krok czasowy na **30 minut** (wartość `30`). Jest to standardowy krok w Smart Storage EMS, idealnie zsynchronizowany z polskim rynkiem energii i prognozami pogodowymi:

![Krok 13 - Krok czasowy optymalizacji 30 minut](images/emhass/13-emhass-param-time-step-30.png)

```json
"optimization_time_step": 30,
```

---

### 3. Pojemność nominalna magazynu energii (`battery_nominal_energy_capacity`)
Wpisz pojemność znamionową swojego magazynu energii **w Watogodzinach (Wh)**:
* Dla magazynu **5 kWh** wpisz: `5000`
* Dla magazynu **10 kWh** wpisz: `10000`
* Dla magazynu **15 kWh** wpisz: `15000`

![Krok 14 - Pojemność nominalna magazynu w Wh](images/emhass/14-emhass-param-battery-capacity.png)

```json
"battery_nominal_energy_capacity": 10000,
```

---

### 4. Maksymalne moce ładowania i rozładowania baterii
Ustaw parametry `battery_maximum_charge_power` oraz `battery_maximum_discharge_power` zgodnie z mocą ciągłą Twojego falownika / baterii w Watach (np. `3000` dla 3 kW lub `5000` dla 5 kW):

![Krok 15 - Maksymalna moc ładowania i rozładowania baterii](images/emhass/15-emhass-param-charge-discharge-power.png)

```json
"battery_maximum_charge_power": 3000,
"battery_maximum_discharge_power": 3000,
```

---

### 5. Maksymalna moc poboru i oddawania do sieci (Moc przyłączeniowa)
Ustaw parametry `maximum_power_from_grid` oraz `maximum_power_to_grid` zgodnie z Twoją mocą przyłączeniową z umowy dystrybucyjnej (np. `9000` dla 9 kW lub `14000` dla 14 kW):

![Krok 16 - Maksymalna moc wymiany z siecią](images/emhass/16-emhass-param-grid-power.png)

```json
"maximum_power_from_grid": 9000,
"maximum_power_to_grid": 9000,
```

Po uzupełnieniu parametrów kliknij niebieski przycisk **Save Configuration** na dole ekranu.

---

## Część IV: Pobranie API Token i połączenie ze Smart Storage EMS

W nowszych wersjach EMHASS (v0.19+) dostęp do API REST jest zabezpieczony tokenem autoryzacyjnym.

1. W panelu EMHASS przejdź do widoku głównego **Dashboard** (lub odśwież stronę).
2. W prawym górnym rogu kliknij przycisk **API Token**:

![Krok 17 - Przycisk API Token w panelu EMHASS](images/emhass/17-emhass-dashboard-api-token.png)

3. Wyświetli się Twój unikalny ciąg znaków tokena – skopiuj go do schowka.
4. **W integracji Smart Storage EMS:**
   * Podczas dodawania integracji lub w jej opcjach (*Ustawienia -> Urządzenia oraz usługi -> Smart Storage EMS -> Konfiguruj -> Połączenie z EMHASS*):
   * **Adres URL EMHASS:** wpisz `http://localhost:5000` (lub `http://127.0.0.1:5000`).
   * **Token API EMHASS:** wklej skopiowany token.

---

## Część V: Weryfikacja poprawności działania w logach

Aby upewnić się, że dodatek pracuje w 100% poprawnie:

1. Przejdź w Home Assistant do: **Ustawienia -> Aplikacje (Dodatki)**:

![Krok 18 - Menu Aplikacje w Ustawieniach](images/emhass/18-ha-settings-apps-menu.png)

2. Na liście zainstalowanych aplikacji zobaczysz kafelek **EMHASS** z zieloną kropką i statusem **Uruchomiono**:

![Krok 19 - EMHASS na liście zainstalowanych aplikacji](images/emhass/19-ha-apps-emhass-running.png)

3. Kliknij w kafelek EMHASS – w podsumowaniu zobaczysz bieżące, bardzo niskie zużycie zasobów procesora i pamięci RAM (zazwyczaj poniżej 1% CPU):

![Krok 20 - Stabilne zużycie zasobów dodatku](images/emhass/20-addon-emhass-resource-usage.png)

4. Przejdź do zakładki **Log** u góry ekranu. Powinieneś zobaczyć czyste, zielone komunikaty potwierdzające pomyślny start serwera:
   ```text
   INFO in web_server: Launching the emhass webserver at: http://0.0.0.0:5000
   INFO in api_auth: API access control is on...
   INFO in web_server: Initialization complete
   INFO in web_server: Full initialization completed
   ```

![Krok 21 - Czysty log uruchomienia serwera EMHASS](images/emhass/21-emhass-log-webserver-running.png)

Gratulacje! Twój matematyczny silnik optymalizacyjny EMHASS jest w pełni skonfigurowany, zabezpieczony i połączony ze Smart Storage EMS. Od tej chwili system co 30 minut autonomicznie optymalizuje przepływy energii w Twoim domu.

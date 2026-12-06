# Porównanie systemów zarządzania magazynem energii (EMS / HEMS) — Open-Source i Komercyjne (PL / EU)

<p align="center">
  <strong>🇵🇱 Polski</strong> &nbsp;|&nbsp; <a href="COMPARISON_EMS_SOLUTIONS_EN.md">🇬🇧 English</a>
</p>

Zestawienie najpopularniejszych rozwiązań do inteligentnego sterowania magazynem energii w Home Assistant oraz komercyjnych systemów EMS dostępnych w Polsce i Europie.

Dokument opisuje **wyłącznie fakty techniczne** (architekturę, wymagania, koszty i realne ograniczenia każdego narzędzia — w tym ograniczenia samego **Smart Storage EMS v1.5.1**), aby ułatwić świadomy wybór pod konkretną instalację.

---

## 1. Systemy Open-Source w ekosystemie Home Assistant

| Cecha | **Smart Storage EMS** (`v1.5.1`) | **Predbat** (`batpred`) | **Czysty EMHASS** | **HAEO** (`hass-energy/haeo`) | **PowerSync** (`bolagnaise/PowerSync`) | **Akkudoktor EOS** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Licencja / Koszt** | Open-Source (AGPL v3), 0 zł | Open-Source, 0 zł | Open-Source (MIT), 0 zł | Open-Source, 0 zł | Open-Source (HACS) + opcjonalna chmura ($4.99/mc) / GitHub Sponsors | Open-Source, 0 zł |
| **Architektura** | Natywna integracja HACS + wymagany dodatek **EMHASS** | Dedykowany Add-on HA (lub legacy AppDaemon) | Osobny Add-on HA lub kontener Docker | Natywna integracja HACS (bez dodatku Docker) | Natywna integracja HACS (wbudowany solver) | Osobny serwer/backend + mostki community do HA |
| **Silnik optymalizacji** | LP / MILP (przez EMHASS) + warstwa wykonawcza w HA | Własna symulacja / heurystyka kosztowa w Pythonie | LP / MILP (48h MPC) | LP oparty na grafie przepływów energii | Wbudowany solver LP (`powersync-optimiser`) | Algorytm genetyczny / predykcyjny |
| **Konfiguracja** | 100% UI (`Config Flow` w HA) + konfiguracja dodatku EMHASS | Plik `apps.yaml` (szablony per falownik) + encje pomocnicze | Web UI / pliki konfiguracyjne + własny YAML/Jinja2 w HA | UI w HA (definicja węzłów grafu) | UI (`Config Flow` w HA) | Konfiguracja backendu + konfiguracja mostka HA |
| **Bezpośrednie sterowanie falownikiem** | **Tak** (wbudowany HAL + zabezpieczenia sprzętowe) | **Tak** (szablony mapowania w `apps.yaml`) | **Nie** (wylicza tylko plan — sterowanie trzeba napisać samemu) | **Nie** (z założenia tylko optymalizator; sterowanie po stronie automatyzacji HA) | **Tak** (przez integracje HA / API) | **Nie bezpośrednio** (wymaga zewnętrznych automatyzacji/mostków) |
| **Wspierane falowniki** | **6 rodzin natywnie** (GoodWe, Deye/SunSynk/Sol-Ark, Hoymiles HIT, FoxESS, Sofar Solar, SolaX Power) **+ dowolny inny falownik w trybie Generic / Custom YAML** (`sensor.smart_storage_ems_zalecana_akcja`) | Bardzo szeroka lista (m.in. GivEnergy, FoxESS, Solis, LuxPower, SolarEdge, Deye/SunSynk, Sofar, Sungrow, Huawei, Tesla, Sigenergy, Enphase, SolarAssistant) | Dowolny (użytkownik sam pisze logikę wykonawczą) | Dowolny (użytkownik sam pisze logikę wykonawczą) | Wybrane systemy (m.in. Tesla Powerwall, Sigenergy, FoxESS, SolaX, GoodWe — zależnie od integracji HA) | Dowolny (przez mostki HA / zewnętrzne skrypty) |
| **Polskie taryfy (G11–G13s) + święta + RCE PSE** | **Tak, wbudowane** (G11, G12, G12w, G12r, G12n, G13, G13s + kalendarz świąt PL + bezpośrednie API PSE RCE) | Brak natywnego wsparcia (wymaga własnych źródeł cen; projektowany głównie pod UK / Octopus) | Brak natywnego wsparcia (wymaga własnych sensorów i szablonów wektorów cen) | Brak natywnego wsparcia (korzysta z zewnętrznych sensorów cen) | Głównie taryfy dynamiczne (Amber, Flow Power, Octopus, EPEX, ENTSO-E); brak wbudowanych polskich taryf G12/G13 i PSE RCE | Głównie rynek DACH (EPEX Spot / Tibber / aWATTar) |
| **Ochrona przed importem w czasie rzeczywistym** | **Tak** (ImportGuard 2.0 z debounce, cooldownem i bramką ekonomiczną) | Częściowa (zależna od interwału pętli i trybów falownika) | Brak (wymaga własnych automatyzacji) | Brak (wymaga własnych automatyzacji) | Zależna od sterownika falownika | Brak w rdzeniu (po stronie automatyzacji) |
| **Ochrona EEPROM / Flash falownika** | **Tak** (deadbandy, anty-flapping, trwały licznik zapisów) | Zależna od konfiguracji użytkownika | Zależna od automatyzacji użytkownika | Zależna od automatyzacji użytkownika | Zależna od konfiguracji | Zależna od mostka |
| **Wbudowane karty Lovelace** | **Tak — 3 karty** (sterowanie + ekonomia decyzji, wykres 48h, autodiagnostyka), dwujęzyczne PL/EN | Karty/tabele generowane przez Predbat / community | Brak (podstawowy wykres w Web UI EMHASS) | Standardowe encje HA | Standardowe encje HA / własne karty | Zależne od wybranego mostka HA |
| **Dojrzałość / społeczność** | Młodszy projekt, mniejsza społeczność | Bardzo duża społeczność (szczególnie UK), wieloletni rozwój | Bardzo duża globalna społeczność, standard akademicki/DIY | Nowy, dynamicznie rozwijany projekt | Rosnąca społeczność (głównie AU / UK / EU) | Duża społeczność w Niemczech (DACH) |

---

## 2. Porównanie z komercyjnymi systemami EMS (rynek PL / EU)

| Cecha | **Smart Storage EMS** (`v1.5.1`) | **GbbOptimizer** (`gbbsoft.pl`) | **Solbat EMS** (np. `R1 mini`) i podobne pudełka (CBF EMS, ProfitEMS) |
| :--- | :--- | :--- | :--- |
| **Model biznesowy / koszt** | **0 zł** (darmowy Open-Source, AGPL v3) | **Abonament (SaaS):** ok. 100–200 zł/rok (10–30 kWh; rośnie z pojemnością) | **Zakup sprzętu:** ok. 1 200–1 300 zł (Solbat R1 mini) + ew. usługi |
| **Gdzie działa** | **100% lokalnie** (w Twoim Home Assistant) | **Chmura SaaS** (często + lokalny łącznik / przekierowanie dongla / HA) | **Lokalne pudełko DIN** (często z panelem/chmurą producenta) |
| **Otwartość kodu i algorytmu** | 100% otwarty kod (pełny wgląd w każdą decyzję i wektor) | Zamknięty kod (*black-box*) | Zamknięty firmware (*black-box*) |
| **Wymagany Home Assistant** | **Tak** (+ dodatek EMHASS) | Nie (ale integruje się z HA, Shelly, Tuya, Supla) | Nie (działa samodzielnie po RS485/CAN) |
| **Wsparcie falowników** | 6 rodzin natywnie + dowolny falownik w trybie Generic / Custom YAML ([poradnik](HOWTO_GENERIC_INVERTER_YAML.md)) | Bardzo szerokie (Victron, Deye, Sofar, GoodWe, Sungrow, Solis, Hoymiles, Afore, Hinen, Solarman, HA) | Bardzo szerokie (Deye, Sofar, FoxESS, GoodWe, SolaX, Hoymiles, Growatt, Solplanet i in.) |
| **Obsługa polskich taryf / RCE** | Tak (G11–G13s + bezpośrednie API PSE RCE) | Tak (TGE / RDN / RCE / taryfy polskie) | Tak (RCE / taryfy dynamiczne) |
| **Kwalifikacja do dotacji (np. PME 2)** | **Nie** (projekt open-source bez certyfikacji komercyjnej i faktury na EMS) | Zależna od regulaminu programu (usługa SaaS, brak fizycznego kontrolera) | **Tak** (dedykowany sprzęt z fakturą i dokumentacją pod dotacje) |
| **Integracja ze Smart Home (kalendarz, pompa, EV)** | Pełna natywna integracja z całym ekosystemem HA | Dobra (EV, Shelly, Tuya, Supla, HA) | Ograniczona (zwykle wbudowane przekaźniki 10 A na grzałkę/styk SG Ready) |

---

## 3. Narzędzia komplementarne (często mylone z pełnym EMS)

* **evcc (`evcc-io/evcc`):** Najbardziej dopracowane narzędzie open-source do ładowania samochodów elektrycznych (EV) z nadwyżek PV (przełączanie faz, obsługa kilkudziesięciu wallboxów i taryf dynamicznych). Posiada podstawową kontrolę blokowania rozładowania baterii przy ładowaniu EV, ale nie zastępuje 48-godzinnego optymalizatora magazynu energii i taryf strefowych. Świetnie **uzupełnia się** z EMS.
* **Energy Hub Poland:** Polska integracja HACS dostarczająca dane o cenach RCE/TGE, taryfach OSD oraz symulator opłacalności taryf. Jest warstwą danych i analityki — nie steruje falownikiem.
* **Batcontrol (`MaStr/batcontrol`):** Lekki niemiecki add-on/Docker do arbitrażu baterii pod taryfy dynamiczne (Tibber, aWATTar, EPEX), popularny przy falownikach Fronius/SMA/BYD.
* **SEM Community (`traktore-org/sem-community`):** Szybki (pętla 10 s) router nadwyżek PV oparty na priorytetach odbiorników, bez optymalizacji 48h i arbitrażu cenowego.

---

## 4. Uczciwe podsumowanie: kiedy wybrać co?

* **Wybierz Smart Storage EMS (`v1.5.0`), jeśli:** masz Home Assistant oraz falownik z jednej z 6 wspieranych rodzin (GoodWe, Deye/SunSynk, Hoymiles, FoxESS, Sofar, SolaX), mieszkasz w Polsce/EU, chcesz **0 zł abonamentu**, konfiguracji z UI zamiast `apps.yaml`, gotowych taryf G11–G13s + RCE PSE, ochrony EEPROM i ImportGuarda — i akceptujesz konieczność uruchomienia dodatku EMHASS.
* **Wybierz Predbat, jeśli:** mieszkasz w UK (Octopus Energy), masz GivEnergy / Solis / Huawei / SolarEdge lub nie przeszkadza Ci konfiguracja przez `apps.yaml`.
* **Wybierz czysty EMHASS lub HAEO, jeśli:** chcesz samemu zbudować od zera własny model matematyczny (np. niestandardowe obciążenia przesuwalne, wiele magazynów w grafie) i lubisz pisać własne automatyzacje wykonawcze w HA.
* **Wybierz GbbOptimizer, jeśli:** nie chcesz utrzymywać własnego HA/EMHASS, masz falownik niewspierany w Smart Storage EMS (np. Victron, Sungrow, Afore) i akceptujesz chmurę oraz roczny abonament.
* **Wybierz Solbat EMS (lub podobne pudełko DIN), jeśli:** nie używasz Home Assistant albo potrzebujesz fizycznego, certyfikowanego kontrolera z fakturą pod program dotacyjny.

### Realne ograniczenia Smart Storage EMS `v1.5.1` (stan obecny)
1. **Zależność od zewnętrznego dodatku EMHASS:** wymaga osobnej instalacji i poprawnej konfiguracji EMHASS (w tym `set_use_battery: true` oraz ewentualnego tokena API).
2. **6 rodzin z natywnym sterownikiem HAL:** dla pozostałych marek (Huawei, Fronius, SMA, SolarEdge, Victron, Growatt, Tesla) dostępny jest tryb **Generic / Custom YAML**, wymagający dodania własnej krótkiej automatyzacji wykonawczej w HA ([gotowy przykład](HOWTO_GENERIC_INVERTER_YAML.md)).
3. **Brak certyfikacji komercyjnej:** jako projekt open-source nie służy do rozliczania dotacji wymagających zakupu komercyjnego urządzenia EMS.
4. **Mniejsza społeczność:** projekt jest młodszy niż Predbat czy EMHASS, więc baza gotowych poradników dla nietypowych konfiguracji jest mniejsza.

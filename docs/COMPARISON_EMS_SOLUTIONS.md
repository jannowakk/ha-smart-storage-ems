# Porównanie systemów zarządzania magazynem energii (EMS / HEMS) — Open-Source i Komercyjne (PL / EU)

<p align="center">
  <strong>🇵🇱 Polski</strong> &nbsp;|&nbsp; <a href="COMPARISON_EMS_SOLUTIONS_EN.md">🇬🇧 English</a>
</p>

Kompleksowe, techniczne zestawienie systemów EMS/HEMS do zarządzania magazynem energii i optymalizacji kosztów pod taryfy strefowe (G12w, G13) oraz ceny dynamiczne (PSE RCE). 

Dokument opisuje **wyłącznie fakty inżynieryjne** (architekturę, silniki decyzyjne, podatność na zużycie falownika, obsługę pomp ciepła, koszty zakupu/subskrypcji oraz realne ograniczenia każdego narzędzia — w tym samego **Smart Storage EMS**), aby ułatwić świadomy wybór pod konkretną instalację.

---

## 1. Systemy Open-Source w ekosystemie Home Assistant

| Cecha | **Smart Storage EMS** | **Predbat** (`batpred`) | **Czysty EMHASS** | **HAEO** (`hass-energy/haeo`) | **PowerSync** (`bolagnaise/PowerSync`) | **Akkudoktor EOS** | **Deye Energy Manager** (`pasierbrg`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Licencja / Koszt** | **Open-Source (AGPL v3), 0 zł** | Open-Source, 0 zł | Open-Source (MIT), 0 zł | Open-Source, 0 zł | Open-Source (HACS) + opcjonalna chmura ($4.99/mc) / GitHub Sponsors | Open-Source, 0 zł | Open-Source (MIT), 0 zł |
| **Link do projektu** | [GitHub Repo](https://github.com/jannowakk/ha-smart-storage-ems) | [GitHub Repo](https://github.com/springfall2008/batpred) | [Dokumentacja EMHASS](https://emhass.readthedocs.io/) | [GitHub Repo](https://github.com/hass-energy/haeo) | [GitHub Repo](https://github.com/bolagnaise/PowerSync) | [GitHub Repo](https://github.com/Akkudoktor-EOS/EOS) | [GitHub Repo](https://github.com/pasierbrg/deye-energy-manager) |
| **Architektura** | Natywna integracja HACS + bezstanowy dodatek **EMHASS** | Dedykowany Add-on HA (lub legacy AppDaemon) | Osobny Add-on HA lub kontener Docker | Natywna integracja HACS (bez dodatku Docker) | Natywna integracja HACS (wbudowany solver) | Osobny serwer/backend + mostki community do HA | Natywna integracja HACS (czysty Python, bez dodatku) |
| **Silnik optymalizacji** | **MILP / LP (48h MPC)** przez EMHASS | Własna symulacja / heurystyka krokowa w Pythonie | LP / MILP (48h MPC) | LP oparty na grafie przepływów energii | Wbudowany solver LP (`powersync-optimiser`) | Algorytm genetyczny / predykcyjny | Lokalna deterministyczna heurystyka / symulator 48h (`Optimizer Core`) + opcjonalne doradcze AI |
| **Konfiguracja** | **100% UI (`Config Flow` w HA)** | Plik `apps.yaml` + encje pomocnicze | Web UI / pliki konfiguracyjne + własny YAML/Jinja2 w HA | UI w HA (definicja węzłów grafu) | UI (`Config Flow` w HA) | Konfiguracja backendu + konfiguracja mostka HA | UI (`Config Flow` w HA) + karta konfiguracji |
| **Bezpośrednie sterowanie falownikiem** | **Tak** (wbudowany HAL + zabezpieczenia sprzętowe) | **Tak** (szablony mapowania w `apps.yaml`) | **Nie** (wylicza tylko plan — sterowanie po stronie użytkownika) | **Nie** (z założenia tylko optymalizator; brak warstwy wykonawczej) | **Tak** (przez integracje HA / API) | **Nie bezpośrednio** (wymaga zewnętrznych automatyzacji/mostków) | **Tak** (mapowanie 24h na 6/6 slotów TOU Deye + readback i rollback transakcyjny) |
| **Wspierane falowniki** | **6 rodzin natywnie** (GoodWe, Deye/SunSynk, Hoymiles HIT, FoxESS, Sofar, SolaX) **+ Generic / Custom YAML** | Bardzo szeroka lista (m.in. GivEnergy, FoxESS, Solis, LuxPower, Deye/SunSynk, Sofar, Sungrow, Huawei) | Dowolny (użytkownik sam pisze logikę wykonawczą) | Dowolny (użytkownik sam pisze logikę wykonawczą) | Wybrane systemy (m.in. Tesla Powerwall, Sigenergy, FoxESS, SolaX, GoodWe) | Dowolny (przez mostki HA / zewnętrzne skrypty) | **Wyłącznie Deye** |
| **Polskie taryfy (G11–G13s) + święta + RCE PSE** | **Tak, wbudowane** (G11, G12, G12w, G12r, G12n, G13, G13s + kalendarz świąt PL + bezpośrednie API PSE RCE) | Brak natywnego wsparcia (skrojony pod rynek UK / Octopus Energy; wymaga własnych sensorów) | Brak natywnego wsparcia (wymaga własnych sensorów i szablonów wektorów cen) | Brak natywnego wsparcia (korzysta z zewnętrznych sensorów cen) | Głównie taryfy zagraniczne (Amber, Octopus, EPEX); brak wbudowanych polskich taryf G12/G13 i PSE RCE | Głównie rynek DACH (EPEX Spot / Tibber / aWATTar) | **Tak, wbudowane** (katalog OSD + sprzedawcy URE 2026, Pstryk AIO, PSE/RCE, własne źródła BUY/SELL) |
| **Ochrona przed importem w czasie rzeczywistym** | **Tak** (**ImportGuard 2.0** z debounce, cooldownem i bramką ekonomiczną) | Częściowa (zależna od interwału pętli i trybów falownika) | Brak (wymaga własnych automatyzacji) | Brak (wymaga własnych automatyzacji) | Zależna od sterownika falownika | Brak w rdzeniu (po stronie automatyzacji) | Brak dedykowanego strażnika czasu rzeczywistego (praca oparta o harmonogram TOU) |
| **Ochrona EEPROM / Flash falownika** | **Tak** (deadbandy, filtry anty-flapping, trwały licznik zapisów) | Zależna od wprawy użytkownika | Zależna od automatyzacji użytkownika | Zależna od automatyzacji użytkownika | Zależna od konfiguracji | Zależna od mostka | Częściowa (pomija identyczne zapisy + readback/rollback; brak deadbandów i trwałego licznika zużycia Flash) |
| **Wbudowane karty Lovelace** | **Tak — 3 karty** (sterowanie + ekonomia decyzji, wykres 48h, autodiagnostyka), dwujęzyczne PL/EN | Karty/tabele generowane przez Predbat / community | Brak (podstawowy wykres w Web UI EMHASS) | Standardowe encje HA | Standardowe encje HA / własne karty | Zależne od wybranego mostka HA | **Tak — 1 rozbudowana karta** z automatyczną rejestracją zasobu (harmonogram, status, ceny/Solcast, statystyki sprzedaży) |

---

## 2. Szczegółowe zestawienie komercyjnych systemów EMS w Polsce

Poniżej zestawiono komercyjne rozwiązania oferowane na polskim rynku (bramki sprzętowe, moduły DIN, platformy SaaS) w porównaniu ze **Smart Storage EMS**:

| Cecha / Parametr | **Smart Storage EMS (SSE)** | **ProfitEMS** ([profitems.pl](https://profitems.pl/)) | **Zeronest Energy** ([zeronest.energy](https://zeronest.energy/)) | **Solbat EMS** ([solbat.pl](https://solbat.pl/)) | **GbbOptimizer** ([gbbsoft.pl](https://gbbsoft.pl/)) | **iONTEC Connect** ([connect.iontec.pl](https://connect.iontec.pl/)) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Model biznesowy / Koszt** | **0 zł** (Open-Source AGPLv3) | **1 190 zł jednorazowo** (ProfitEMS One) lub subskrypcja Flex | Zakup urządzenia sprzętowego (**ok. 1 000–1 500 zł**) | **1 200–1 500 zł** za sterownik DIN (np. R1 mini) | **Abonament roczny:** ~150–250 zł/rok (zależny od kWh baterii) | Zakup sterownika DIN (**ok. 1 500–2 500 zł**) |
| **Architektura sprzętowa** | Dowolny mini PC / terminal (HP T630 itp.) + konwerter RS485-LAN | Dedykowana bramka Wi-Fi wpinana w falownik (**EMS Connect**) | Modem przemysłowy DIN z własną **kartą SIM LTE/GSM** (**Bzyk D200**) | Mikrokontroler na szynę DIN z portami RS485/CAN | Czysty SaaS w chmurze (wymaga mostka Modbus/MQTT/HA) | Sterownik IoT/PLC na szynę DIN (2x RS485, Wi-Fi, Ethernet) |
| **Gdzie liczy się optymalizacja** | **100% lokalnie w sieci domowej** (Home Assistant) | **Chmura zewnętrzna** (serwery dostawcy) | **Chmura zewnętrzna** (serwery dostawcy) | **Lokalny mikrokontroler** (+ chmura podglądu) | **Chmura zewnętrzna** (serwery SaaS) | **Lokalny mikrokontroler** (+ chmura centralna) |
| **Działanie przy braku Internetu** | **Pełne działanie lokalne** (wymaga sieci tylko na pobranie cen/pogody raz na dobę) | Tylko podtrzymanie ostatniej wgranej nastawy (brak optymalizacji) | Zależne od zasięgu GSM; brak sieci = brak korekt planu | Działa lokalnie wg wgranego harmonogramu | Brak działania (chmura traci kontakt z inwerterem) | Podstawowe reguły działają lokalnie offline |
| **Silnik decyzyjny** | **Matematyczny solver MILP / 48h MPC** (globalne optimum kosztowe) | Heurystyka dobowo-okienkowa (okno tanio/drogo) + korekty co 30 min | Heurystyka profilowa (*Defensywna, Neutralna, Agresywna*) | Heurystyka progowa na bazie taryf i cen | Heurystyka optymalizacyjna w chmurze | Proste reguły logiczne (*Rule-Based*) + harmonogramy |
| **Horyzont optymalizacji** | **48 godzin (96 kroków kroczących)** | 24 godziny (plan dobowy układany wieczorem) | Plan dobowy | Plan dobowy | Zależny od konfiguracji w chmurze | Harmonogram godzinowy / reguły bieżące |
| **Fizyka baterii i degradacja** | Ścisły model: Round-Trip (~81%) + *Battery Stress Cost* (LCOS) | Deklarowane uwzględnianie sprawności | Uproszczony wybór bufora (*Mały / Średni / Duży*) | Podstawowy bufor min/max SoC | Parametry sprawności w profilu | Podstawowe ograniczenia min/max SoC |
| **Częstotliwość zapisu do falownika** | **Inteligentna (write-on-change):** zapis tylko przy zmianie strefy/stanu; ochrona EEPROM/Flash | **Deklarowany w dokumentacji zapis co 5 minut** (ryzyko degradacji Flash/EEPROM falowników) | Rejestracja co 1 min / nastawy wg zdarzeń | Nastawy strefowe | Zależna od integracji | Zależna od reguł |
| **Integracja z Pompą Ciepła** | **Pełna integracja cyfrowa w HA** (modulacja, krzywa grzewcza, temperatury) | **Brak w urządzeniu** (wymaga zewnętrznego Home Assistanta) | **Brak** (widzi tylko bilans na liczniku RS485) | Zazwyczaj tylko **styk bezpotencjałowy SG Ready** (on/off) | Przez zewnętrzne encje (np. Shelly / Tuya / HA) | Zewnętrzny moduł przekaźnikowy **SG Ready** (on/off) |
| **Ochrona przed importem w szczycie** | **ImportGuard 2.0** (tłumi piki sprężarki w czasie rzeczywistym) | Brak aktywnego mechanizmu dławienia | Brak dedykowanego mechanizmu | Standardowy bilans falownika | Zależna od automatyzacji | Zależna od czasu reakcji reguł |
| **Transparentność algorytmu** | **Biała skrzynka (100% open-source)**; pełny wgląd w każdy wektor | Zamknięty kod (*black-box*) w chmurze | Zamknięty kod (*black-box*) w chmurze | Zamknięty firmware (*black-box*) | Zamknięty kod (*black-box*) w chmurze | Zamknięty firmware (*black-box*) |
| **Główny profil odbiorcy** | Wymagający prosument stawiający na oszczędności i smart home | Prosument szukający prostej aplikacji z AI i papieru pod dotację | Instalatorzy, spółdzielnie, agregatorzy pod OSD / DSR | Klienci instalatorów pod prosty montaż DIN | Użytkownicy wielu marek falowników bez własnego HA | Instalatorzy pod dotacje i proste sterowanie obiektowe |
| **Faktura / Certyfikat pod PME 2** | **Nie** (projekt wolnego oprogramowania) | **Tak** (certyfikaty NIS2, CRA, RED DA, faktura) | **Tak** (certyfikaty NIS2, CRA, RED DA, faktura) | **Tak** (certyfikowane urządzenie z fakturą) | Zależnie od interpretacji programu (brak sprzętu) | **Tak** (deklaracje CE, RoHS, EMC, LVD) |

---

## 3. Szczegółowa analiza rozwiązań komercyjnych

### A. ProfitEMS
* **Zalety:** Bardzo estetyczna aplikacja mobilna (iOS/Android), moduł asystenta głosowego AI odpowiadającego na pytania o zużycie, gotowe oświadczenia cyberbezpieczeństwa (NIS2, CRA, RED DA) pod dotację PME 2.
* **Wady i ryzyka inżynieryjne:**
  * W oficjalnej dokumentacji technicznej (`profitems.pl/jak-to-dziala`) deklarują zapisywanie nastaw falownika co 5 minut. W przypadku większości falowników hybrydowych (m.in. Deye, FoxESS, Sofar, SolaX, GoodWe), które rejestry konfiguracyjne (tryby pracy ToU, moce, Min SoC) utrwalają w pamięci nieulotnej Flash/EEPROM mikrokontrolera (DSP/ARM), zapisywanie stałych nastaw co 5 minut oznacza ponad 105 000 cykli zapisu rocznie. Może to prowadzić do przedwczesnego wyczerpania limitu cykli zapisu komórek pamięci procesora falownika.
  * Brak fizycznych wyjść przekaźnikowych ani magistrali do pompy ciepła – producent sugeruje sterowanie pompą poprzez... postawienie Home Assistanta, co rodzi pytanie o sens płacenia za zewnętrzną bramkę chmurową.

### B. Zeronest Energy
* **Zalety:** Wbudowany modem komórkowy LTE/GSM z własną kartą SIM w urządzeniu **Bzyk D200** – instalator nie musi łączyć się z domowym Wi-Fi ani prosić klienta o hasło do sieci. Gotowość na integrację telemechaniki z OSD (IRiESD) w modelu **Świetlik D300**.
* **Wady i ryzyka inżynieryjne:**
  * Silnik decyzyjny nie rozwiązuje formalnego zadania optymalizacji liniowej – opiera się na uproszczonych profilach behawioralnych (*Defensywna, Neutralna, Agresywna*) oraz suwaku rezerwy (*Mały/Średni/Duży*).
  * Nowa instalacja wymaga aż ok. **14 dni „fazy nauki”** przed dopuszczeniem automatyki do pracy.
  * System projektowany głównie pod kątem agregatorów energii i OSD (usługi elastyczności sieci), a nie pod maksymalizację autokonsumpcji i bezwładności termicznej budynku. Brak cyfrowego sterowania pompami ciepła.

### C. Solbat EMS (oraz pokrewne CBF EMS)
* **Zalety:** Trwałe, fizyczne urządzenie montowane w rozdzielnicy na szynę DIN. Idealny podkład formalny pod fakturę do programów dofinansowań (Mój Prąd, PME).
* **Wady i ryzyka inżynieryjne:**
  * Zamknięte oprogramowanie typu *black-box*. Użytkownik nie ma wglądu w to, dlaczego algorytm podjął daną decyzję.
  * Sterowanie odbiornikami ciepła (pompy ciepła, grzałki) ograniczone niemal wyłącznie do zero-jedynkowego styku przekaźnikowego SG Ready – brak możliwości modulowania mocy inwertera pompy ciepła pod strefy dynamiczne.

### D. GbbOptimizer
* **Zalety:** Bardzo szeroka baza obsługiwanych falowników (w tym rzadziej spotykane marki) i brak konieczności posiadania własnego serwera domowego. Dobra znajomość polskiego rynku energii.
* **Wady i ryzyka inżynieryjne:**
  * Model czystego abonamentu SaaS (roczny koszt rzędu 150–250 zł, rosnący wraz z pojemnością baterii).
  * Całkowita zależność od stabilności chmury dostawcy i łącza internetowego w domu.

### E. iONTEC Connect
* **Zalety:** Przemysłowy moduł sprzętowy na szynę DIN (szeroki zakres zasilania 12–30V DC, temperatura pracy od -40°C do +75°C, certyfikaty EMC/LVD).
* **Wady i ryzyka inżynieryjne:**
  * Wczesny etap rozwoju rynkowego.
  * Sterowanie regułowe (Rule-Based) bez zaawansowanego rachunku optymalizacyjnego MPC – brak ścisłego uwzględnienia sprawności cyklu (Round-Trip ~81%) i degradacji baterii przy decyzjach o arbitrażu.

---

## 4. Narzędzia komplementarne (Często mylone z EMS)

* **evcc (`evcc-io/evcc`):** [Strona oficjalna](https://evcc.io/) — światowy standard open-source do inteligentnego ładowania samochodów elektrycznych (EV) z nadwyżek PV (automatyczne przełączanie 1F/3F, obsługa dziesiątek wallboxów). Posiada mechanizm blokowania rozładowania baterii domowej podczas ładowania auta, ale nie zastępuje 48-godzinnego optymalizatora całego domu. Znakomicie **współpracuje równolegle** ze Smart Storage EMS.
* **Energy Hub Poland:** Polska integracja HACS dostarczająca dane o cenach RCE PSE, TGE oraz taryfach OSD wraz z symulatorem. Jest warstwą analityczno-pomiarową, nie steruje sprzętem.
* **Batcontrol:** Niemiecki projekt do arbitrażu baterii pod giełdy EPEX Spot / Tibber, popularny przy falownikach Fronius i SMA.

---

## 5. Podsumowanie decyzyjne: Kiedy co wybrać?

1. **Wybierz Smart Storage EMS (SSE), jeśli:**
   * Posiadasz Home Assistant (lub chcesz go postawić na tanim mini PC / terminalu za ~300 zł).
   * Posiadasz falownik z jednej ze wspieranych rodzin (Deye, GoodWe, Hoymiles, FoxESS, Sofar, SolaX) lub dowolny inny w trybie Generic YAML.
   * Masz pompę ciepła, klimatyzację lub duży magazyn energii i zależy Ci na **pełnej koordynacji termiczno-elektrycznej**.
   * Oczekujesz **0 zł kosztów zakupu i 0 zł abonamentu**, 100% lokalnego przetwarzania danych (prywatność) oraz rzetelnego, matematycznego algorytmu MPC (48h) z ochroną pamięci nieulotnej Flash/EEPROM falownika.

2. **Wybierz ProfitEMS, jeśli:**
   * Nie masz i nie chcesz mieć Home Assistanta, zależy Ci na prostej aplikacji na telefon z asystentem głosowym AI, a instalacja składa się wyłącznie z falownika i baterii.
   * **Bezwzględnie potrzebujesz faktury VAT i oświadczeń cyberbezpieczeństwa pod dotację PME 2.**

3. **Wybierz Zeronest Energy, jeśli:**
   * Falownik zamontowany jest w lokalizacji pozbawionej domowej sieci Wi-Fi/LAN (obiekt gospodarczy, piwnica), a zależy Ci na bezobsługowym połączeniu komórkowym LTE.
   * Szukasz rozwiązania pod kątem przyszłej współpracy ze spółdzielnią energetyczną lub OSD.

4. **Wybierz Solbat / CBF EMS, jeśli:**
   * Wymagasz gotowego, certyfikowanego sterownika na szynę DIN montowanego przez instalatora wyłącznie pod wymogi dotacyjne.

5. **Wybierz Predbat, jeśli:**
   * Mieszkasz w Wielkiej Brytanii i korzystasz z taryf dynamicznych Octopus Energy, bądź masz falownik GivEnergy.

---

### Realne ograniczenia Smart Storage EMS (Stan obecny)
* **Wymóg środowiska Home Assistant:** Wymaga uruchomienia HA oraz dodatku EMHASS (jako bezstanowego silnika optymalizacyjnego).
* **Brak certyfikacji pod komercyjne dotacje:** Jako otwarty projekt open-source nie wystawia faktur VAT ani dokumentacji pod programy dofinansowań wymagające zakupu certyfikowanego sprzętu EMS od wykonawcy.
* **Konieczność podstawowej wiedzy technicznej:** Konfiguracja odbywa się w 100% przez interfejs graficzny UI, ale użytkownik musi potrafić zestawić fizyczne połączenie Modbus z falownikiem (np. konwerter RS485-LAN lub dongle).

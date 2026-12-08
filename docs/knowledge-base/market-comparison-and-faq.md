# Moduł 4: Porównanie Rynkowe i Społeczność

Rzetelna, techniczna analiza porównawcza **Smart Storage EMS (SSE)** na tle rozwiązań komercyjnych (DIN / SaaS) oraz międzynarodowych projektów open-source.

---

## 1. Zestawienie Architektoniczne

| Kryterium | Komercyjne Dongle / DIN (ProfitEMS, Solbat, iONTEC) | Brytyjski Predbat (`batpred`) | **Smart Storage EMS (SSE)** |
| :--- | :--- | :--- | :--- |
| **Model dystrybucji** | Płatny sprzęt (1 000 – 2 500 zł) + abonament roczny | Darmowy Open-Source (GPL) | **100% Darmowy Open-Source (AGPLv3)** |
| **Prywatność i sieć** | Zależność od chmury producenta / SaaS | Lokalny (Home Assistant AppDaemon) | **100% Local-First (Natywna integracja HA)** |
| **Polskie taryfy OSD** | Często uproszczone (brak pełnych stref) | Brak (zaprojektowany pod UK / Octopus) | **Natywne G11, G12w, G13, kalendarz świąt** |
| **Ceny RCE PSE** | Podstawowe | Wymaga rzeźbienia zewnętrznych skryptów | **Automatyczne składanie wektora cen z OSD** |
| **Sterowanie Pompą Ciepła** | Styk bezpotencjałowy SG-Ready (on/off) | Ograniczone | **Płynna ko-optymalizacja termiczna (C.O. + CWU)** |
| **Ochrona Flash/EEPROM** | Często zapis co 5 minut | Zależy od skryptu | **Wbudowany Wear Leveling i State Cache** |
| **Obsługa falowników** | Zazwyczaj wybrane modele (Deye, Solis) | Głównie GivEnergy, Sofar | **Deye, GoodWe, Generic Inverter (każdy falownik)** |

---

## 2. Dlaczego Predbat nie sprawdza się optymalnie w Polsce?

* **Różnica rynkowa:** Predbat powstał z myślą o brytyjskim rynku energii (Octopus Energy), gdzie użytkownik otrzymuje z API jedną, gotową stawkę brutto za kWh w każdym oknie 30-minutowym.
* **Specyfika polska:** W Polsce cena końcowa to suma energii czynnej (RCE z PSE lub TGE) oraz **zmiennych składników dystrybucyjnych OSD**, które w taryfach wielostrefowych (G12w, G13) różnią się drastycznie w zależności od pory dnia, nocy, weekendów i dni ustawowo wolnych od pracy.
* Predbat nie posiada natywnego silnika kalkulacji tych składników, co zmusza użytkownika do pisania dziesiątek linii skomplikowanych szablonów Jinja2. Smart Storage EMS realizuje to z poziomu interfejsu graficznego.

---

## 3. Komercyjne „Czarne Skrzynki” pod dotacje (Mój Prąd / PME)

Większość komercyjnych urządzeń HEMS na szynę DIN powstała jako produkt uzupełniający dla firm instalatorskich, aby spełnić formalny warunek dotacji rządowej:
1. **Prymitywne sterowanie SG-Ready:** Urządzenia te załączają pompę ciepła sygnałem 0/1, co powoduje zrywanie modulacji inwertera, niepotrzebne taktowanie sprężarki i skracanie jej żywotności.
2. **Wieczny abonament (Vendor Lock-in):** Użytkownik płaci abonament za optymalizację własnego magazynu energii, a w przypadku upadłości firmy lub problemów z serwerami producenta urządzenie staje się bezużyteczne.

---

## 4. Status Prawny i Licencja Smart Storage EMS
* **Licencja:** **GNU Affero General Public License v3.0 (AGPL-3.0)**. Gwarantuje ona, że kod pozostanie na zawsze darmowy i otwarty. Każdy, kto oferuje modyfikacje tego oprogramowania jako usługę sieciową (SaaS), ma bezwzględny prawny obowiązek udostępnienia pełnego kodu źródłowego.
* **Znaki towarowe:** Nazwa `Smart Storage EMS™`, `ha-smart-storage-ems™` oraz oprawa graficzna projektu podlegają ochronie prawnej przed nieautoryzowanym wykorzystaniem komercyjnym.

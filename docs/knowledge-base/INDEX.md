# Baza Wiedzy Smart Storage EMS (Knowledge Base)

> **Oficjalna baza wiedzy technicznej, rynkowej i integracyjnej systemu Smart Storage EMS dla Home Assistant.**  
> Ten katalog stanowi ustrukturyzowane źródło prawdy (Single Source of Truth) zoptymalizowane pod kątem czytelności dla użytkowników, przeszukiwania RAG oraz analizy przez agentów AI i modele językowe (LLM).

---

## 🗂️ Struktura i Mapa Modułów

| Moduł | Plik | Zakres tematyczny |
| :--- | :--- | :--- |
| **1. Taryfy, RCE i Arbitraż** | [`rce-and-tariffs.md`](rce-and-tariffs.md) | Ceny godzinowe RCE PSE, net-billing, wymóg taryfy dynamicznej, składanie wektora ceny ze strefami OSD (G12w, G13), kalkulacja opłacalności arbitrażu (LCOS, RTE, dystrybucja). |
| **2. Falowniki i Sprzęt (HAL)** | [`inverters-and-hardware.md`](inverters-and-hardware.md) | Deye Hybrid (SG04LP3 / SG05LP3 / SG01HP3), GoodWe (ET/ES/EH), Generic Inverter, Solarman / Modbus TCP, zużycie pamięci Flash/EEPROM, bezpieczeństwo zasilania awaryjnego (LOAD/EPS) i ochrona przed blackoutem. |
| **3. Architektura i Logika EMS** | [`ems-features-and-logic.md`](ems-features-and-logic.md) | Solver EMHASS (MILP/MPC) a Smart Storage EMS, Strażnik Importu (Zero Import Guard), ko-optymalizator pompy ciepła i CWU (`thermal_solver`), obserwator profilu zużycia P85, specyfika ładowania aut elektrycznych (EV). |
| **4. Porównanie Rynkowe i Społeczność** | [`market-comparison-and-faq.md`](market-comparison-and-faq.md) | Rzetelne zestawienie SSE z komercyjnymi HEMS (ProfitEMS, Solbat, Zeronest, iONTEC, GbbOptimizer) oraz brytyjskim Predbatem, status licencji AGPL-3.0 i znaki towarowe. |
| **5. Szybkie FAQ i Gotowce Social Media** | [`faq-social-media.md`](faq-social-media.md) | Zwięzłe, inżynierskie schematy odpowiedzi przygotowane bezpośrednio na grupy Facebooka, fora i wsparcie techniczne. |

---

## 🖥️ Interaktywny Portal Wizualny (SPA)
Dla użytkowników preferujących interaktywne przeszukiwanie, w katalogu dostępna jest aplikacja SPA:
* **Plik:** [`index.html`](index.html)
* **Funkcje:** Wyszukiwarka fuzzy (`⌘K` / `Ctrl+K`), filtrowanie po tagach i kategoriach, jedno-klikowe kopiowanie gotowców na FB, interaktywny kalkulator opłacalności arbitrażu RCE.

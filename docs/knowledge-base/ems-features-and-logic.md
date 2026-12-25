# Moduł 3: Architektura i Logika Smart Storage EMS

Niniejszy dokument opisuje podstawy funkcjonowania **Smart Storage EMS**, podział ról z EMHASS oraz model predykcji zużycia.

---

## 1. Rola Solvera EMHASS vs Smart Storage EMS

Wielu użytkowników pyta, dlaczego sam solver programowania liniowego (EMHASS) nie wystarcza do poprawnego sterowania baterią.

```
       ┌────────────────────────┐
       │   EMHASS (MILP Plan)   │  <-- Dyskretne okna czasowe (np. co 30 min)
       └───────────┬────────────┘      Nie zna fizyki pętli i skoków sekundowych
                   │
                   ▼ (Wektor decyzji)
       ┌────────────────────────┐
       │   Smart Storage EMS    │  <-- Pętla czasu rzeczywistego
       │ ┌────────────────────┐ │
       │ │ Zero Import Guard  │ │  <-- Natychmiastowe dławienie importu z sieci
       │ ├────────────────────┤ │
       │ │ Flash Protection   │ │  <-- Filtrowanie zapisów do mikrokontrolera
       │ ├────────────────────┤ │
       │ │ Dynamic Min SoC    │ │  <-- Ochrona przed blackoutem (alerty IMGW)
       │ └────────────────────┘ │
       └────────────────────────┘
```

* **EMHASS:** Globalna optymalizacja kosztowa doby naprzód (Mixed-Integer Linear Programming). Wyznacza optymalny profil energetyczny baterii na podstawie wektora cen i prognozy PV.
* **Smart Storage EMS:** Warstwa wykonawcza. Monitoruje sieć na bieżąco, koryguje plany w przypadku nagłych anomalii (np. nieoczekiwane zachmurzenie, włączenie czajnika) i bezpiecznie komunikuje się z falownikiem.

---

## 2. Statystyczny Obserwator Zużycia P85 vs Średnia (P50)

### 2.1. Dlaczego średnia arytmetyczna zawodzi?
Rozkład zużycia energii elektrycznej w domu jednorodzinnym charakteryzuje się grubym prawym ogonem (asymetrią wywołaną okresowym włączaniem odbiorników dużej mocy: piekarnik, płyta indukcyjna, pralka, suszarka).
* Zwykła średnia zaniża szczytowe zapotrzebowanie.
* Solver planujący rezerwę baterii w oparciu o średnią zostawi w akumulatorze za mało energii $\rightarrow$ dom zacznie zaciągać najdroższy prąd z sieci w godzinach szczytowych.

### 2.2. Matematyka P85
Dla każdego 30-minutowego slotu doby $k \in [0, 47]$:
$$P85_k = \text{Percentile}_{85}(\{P_{hist}(d, k) \mid d \in \text{Dni historyczne}\})$$
Gwarantuje to, że w **85% przypadków** bateria z nawiązką pokryje domowe zapotrzebowanie w szczycie.

### 2.3. Specyfika Użytkowników Aut Elektrycznych (EV)
Nieregularne ładowanie samochodu z domowego wallboxa (7–11 kW) potrafi zafałszować profil historyczny (zwiększając dobowe zużycie z np. 35 kWh do 75 kWh).
* **Zalecenie konfiguracji:** Do uczenia obserwatora P85 należy wskazywać sensor zużycia domu **z wyłączeniem podlicznika ładowarki EV**.
* Ładowanie samochodu powinno być traktowane jako osobne, elastyczne obciążenie deferowalne (deferrable load).

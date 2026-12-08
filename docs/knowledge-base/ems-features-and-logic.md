# Moduł 3: Architektura i Logika Smart Storage EMS

Niniejszy dokument opisuje matematyczne i fizyczne podstawy funkcjonowania algorytmów **Smart Storage EMS**, w tym ko-optymalizację energii termicznej i elektrycznej oraz modele predykcji zużycia.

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
       │   Smart Storage EMS    │  <-- Pętla czasu rzeczywistego (co 60s / 100ms)
       │ ┌────────────────────┐ │
       │ │ Zero Import Guard  │ │  <-- Natychmiastowe dławienie importu z sieci
       │ ├────────────────────┤ │
       │ │ Flash Protection   │ │  <-- Filtrowanie zapisów do mikrokontrolera
       │ ├────────────────────┤ │
       │ │ Dynamic Min SoC    │ │  <-- Ochrona przed blackoutem (alerty IMGW)
       │ └────────────────────┘ │
       └────────────────────────┘
```

* **EMHASS:** Globalna optymalizacja kosztowa doby naprzód (Mixed-Integer Linear Programming). Wyznacza optymalny profil energetyczny baterii i pomp ciepła na podstawie wektora cen i prognozy PV.
* **Smart Storage EMS:** Warstwa wykonawcza. Monitoruje sieć w pętli milisekundowej, koryguje plany w przypadku nagłych anomalii (np. nieoczekiwane zachmurzenie, włączenie czajnika) i bezpiecznie komunikuje się z falownikiem.

---

## 2. Wyjaśnienie Zjawisk Wykresowych: Czerwone Szpilki Importu (3.8 kW)

### 2.1. Zjawisko
Użytkownicy obserwują w taniej strefie nocnej (np. taryfa G12w / G13) gwałtowny skok importu z sieci o wartości rzędu **~3500–3800 W**, podczas gdy:
* Krzywa naładowania baterii (SoC) jest całkowicie płaska,
* Podstawowe zużycie domu wynosi zaledwie 300–400 W.

### 2.2. Wyjaśnienie Inżynieryjne (`thermal_solver.py`)
To **NIE JEST** ładowanie baterii ani błąd integracji. Odpowiada za to moduł ko-optymalizacji cieplnej:
$$P_{grid}[t] = P_{load\_base}[t] + P_{hp\_heating}[t] + P_{hp\_dhw}[t] - P_{pv}[t] + P_{batt\_charge}[t]$$

W nocy, gdy prąd jest najtańszy w dobie:
1. **Grzanie CWU ($P_{hp\_dhw}$):** Solver planuje wygrzewanie zasobnika ciepłej wody użytkowej sprężarką lub grzałką (nominalnie **1800 W**).
2. **Akumulacja ciepła w podłogówce ($P_{hp\_heating}$):** W celu zabezpieczenia budynku przed drogim szczytem porannym, pompa ciepła akumuluje ciepło w jastrychu (ok. **1800–2000 W**).
3. **Suma:** $1800\text{ W} + 2000\text{ W} = 3800\text{ W}$ czystego poboru na cele grzewcze. Bateria w tym czasie bezpiecznie czeka na drogie godziny szczytu, oszczędzając cykle na arbitraż.

---

## 3. Statystyczny Obserwator Zużycia P85 vs Średnia (P50)

### 3.1. Dlaczego średnia arytmetyczna zawodzi?
Rozkład zużycia energii elektrycznej w domu jednorodzinnym charakteryzuje się grubym prawym ogonem (asymetrią wywołaną okresowym włączaniem odbiorników dużej mocy: piekarnik, płyta indukcyjna, pralka, suszarka).
* Zwykła średnia zaniża szczytowe zapotrzebowanie.
* Solver planujący rezerwę baterii w oparciu o średnią zostawi w akumulatorze za mało energii $\rightarrow$ dom zacznie zaciągać najdroższy prąd z sieci w godzinach szczytowych.

### 3.2. Matematyka P85
Dla każdego 30-minutowego slotu doby $k \in [0, 47]$:
$$P85_k = \text{Percentile}_{85}(\{P_{hist}(d, k) \mid d \in \text{Dni historyczne}\})$$
Gwarantuje to, że w **85% przypadków** bateria z nawiązką pokryje domowe zapotrzebowanie w szczycie.

### 3.3. Specyfika Użytkowników Aut Elektrycznych (EV)
Nieregularne ładowanie samochodu z domowego wallboxa (7–11 kW) potrafi zafałszować profil historyczny (zwiększając dobowe zużycie z np. 35 kWh do 75 kWh).
* **Zalecenie konfiguracji:** Do uczenia obserwatora P85 należy wskazywać sensor zużycia domu **z wyłączeniem podlicznika ładowarki EV**.
* Ładowanie samochodu powinno być traktowane jako osobne, elastyczne obciążenie deferowalne (deferrable load).

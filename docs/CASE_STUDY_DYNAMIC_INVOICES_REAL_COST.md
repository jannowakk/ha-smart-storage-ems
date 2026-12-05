# Studium Przypadku: Analiza 3 Rzeczywistych Faktur w Taryfie Dynamicznej (Listopad) i Urealnienie o Straty AC/DC oraz Degradację Baterii

*Dokument inżynieryjno-ekonomiczny oparty o trzy w pełni zanonimizowane, rzeczywiste rozliczenia listopadowe instalacji prosumenckich z magazynem energii.*  
*Cel opracowania: obiektywna, bezstronna analiza liczb widocznych na fakturach, mechanizmów rozliczeniowych (depozyt, bonus lojalnościowy, tarcza cenowa) oraz rzeczywistego kosztu energii po uwzględnieniu fizyki magazynu energii (sprawność AC/DC i degradacja ogniw LiFePO4).*

---

## 1. Zestawienie Zbiorcze 3 Zanonimizowanych Faktur (Stan „na papierze”)

Wszystkie trzy przypadki pochodzą z tego samego miesiąca (listopad — niska produkcja PV, wysokie wieczorne szczyty cenowe na rynku RDN/RCE).

| Parametr z faktury | Przypadek 1 (Duży pobór, niska dystrybucja) | Przypadek 2 (Duży pobór, wysoka dystrybucja) | Przypadek 3 (Mały pobór, wysoki eksport) |
| :--- | :---: | :---: | :---: |
| **Pobrana energia** | `1 385,54 kWh` | `1 435,20 kWh` | `406,91 kWh` |
| **Średnia cena surowa (energia + obsługa, brutto)** | `1,066 zł/kWh` | `1,140 zł/kWh` | `1,079 zł/kWh` |
| **Rabat – Tarcza cenowa (brutto)** | `-634,52 zł` | `-763,02 zł` | `-191,33 zł` |
| **Średnia cena energii po Tarczy (brutto)** | `0,608 zł/kWh` | `0,609 zł/kWh` | `0,609 zł/kWh` |
| **Opłaty dystrybucyjne (brutto)** | `202,45 zł` (`0,146 zł/kWh`) | `355,19 zł` (`0,247 zł/kWh`) | `101,67 zł` (`0,250 zł/kWh`) |
| **Akcyza + ewentualna subskrypcja** | `6,93 zł` | `37,18 zł` *(w tym 30 zł abonament)* | `2,03 zł` |
| **Wartość brutto faktury (z Tarczą)** | **`1 052,97 zł`** (`0,760 zł/kWh`) | **`1 266,19 zł`** (`0,882 zł/kWh`) | **`351,45 zł`** (`0,864 zł/kWh`) |
| **Wartość brutto faktury (BEZ Tarczy)** | **`1 687,49 zł`** (`1,218 zł/kWh`) | **`2 029,21 zł`** (`1,414 zł/kWh`) | **`542,78 zł`** (`1,334 zł/kWh`) |
| **Oddana energia (eksport)** | `273,06 kWh` | `133,88 kWh` | `460,42 kWh` |
| **Średnia cena sprzedaży (netto / z ×1,23)** | `1,720 zł` / **`2,12 zł/kWh`** | `2,101 zł` / **`2,58 zł/kWh`** | `1,945 zł` / **`2,39 zł/kWh`** |
| **Zasilenie depozytu w tym miesiącu** | `+577,78 zł` | `+345,99 zł` | `+1 101,41 zł` |
| **Pobranie z depozytu prosumenckiego** | `-843,59 zł` | `-873,82 zł` | `-247,75 zł` |
| **Potrącenie z Bonusu Lojalnościowego** | `-209,38 zł` | `-300,15 zł` | `-103,70 zł` |
| **Kwota do zapłaty na fakturze** | **`0,00 zł`** | **`92,22 zł`** | **`0,00 zł`** |
| **Zmiana bilansu środków w miesiącu** *(wpływ − zużyty depozyt − bonus)* | **`-475,19 zł`** | **`-827,98 zł`** | **`+749,96 zł`** |

---

## 2. Jak Powstaje Faktura „0,00 zł”? (Mechanizm Rozliczeniowy)

Na powyższych fakturach widać dwa odrębne mechanizmy, które decydują o końcowej kwocie do zapłaty:

1. **Ustawowy depozyt prosumencki** (zgodnie z ustawą o OZE) pokrywa wyłącznie **energię czynną** (oraz powiązaną opłatę handlową/obsługową). Nie może pokryć opłat dystrybucyjnych OSD ani akcyzy.
2. **Bonus Lojalnościowy** (dodatkowy mechanizm w aneksie prosumenckim u tego sprzedawcy) gromadzi nadwyżki ze sprzedaży energii, które w standardowym ustawowym net-billingu po 12 miesiącach podlegałyby zwrotowi ograniczonemu do 20–30%. Środki te mogą być potrącane na poczet **wszystkich pozycji faktury brutto**, w tym opłat dystrybucyjnych i stałych, pod warunkiem kontynuacji umowy.

Dzięki temu rachunek `0,00 zł` w Przypadku 1 i 3 jest **w pełni realny matematycznie**, jeśli instalacja wcześniej wypracowała nadwyżki w depozycie/bonusie. Jednocześnie „0,00 zł do zapłaty” nie oznacza zerowego kosztu miesiąca — w Przypadku 1 i 2 bilans zgromadzonych środków zmniejszył się odpowiednio o `475,19 zł` i `827,98 zł` (naturalne zużywanie letnich zapasów w sezonie grzewczym).

---

## 3. Urealnienie o Fizykę Magazynu Energii (Straty AC/DC + Degradacja)

Sama faktura od sprzedawcy pokazuje wyłącznie energię zmierzoną na liczniku OSD. Nie uwzględnia dwóch realnych kosztów fizycznych po stronie użytkownika magazynu energii:

### Przyjęte, łagodne założenia fizyczne (LiFePO4 + falownik hybrydowy)
* **Sprawność cyklu AC → DC → AC (round-trip):** **`85%`** (strata konwersji `15%`, czyli aby oddać `1,00 kWh` z baterii, trzeba wcześniej pobrać z sieci `1,176 kWh`).
* **Koszt degradacji cyklu baterii (LCOS):** **`0,20 zł/kWh`** przepuszczonej przez ogniwa (odpowiada łagodnemu wariantowi ~`1 100 – 1 200 zł/kWh` pojemności po dotacji przy `6 000` cyklach i `90%` DoD; dla droższych magazynów bez dotacji parametr ten wynosi ~`0,30–0,37 zł/kWh`).

### Urealniony koszt 1 kWh oddanej z baterii vs przychód ze sprzedaży

| Parametr urealniony | Przypadek 1 | Przypadek 2 | Przypadek 3 | Punkt odniesienia: G13 (T3 = `0,62 zł`) |
| :--- | :---: | :---: | :---: | :---: |
| **Cena zakupu na liczniku (z Tarczą)** | `0,76 zł/kWh` | `0,88 zł/kWh` | `0,86 zł/kWh` | `0,62 zł/kWh` *(taryfa regulowana)* |
| **Realny koszt 1 kWh z baterii (z Tarczą)** *(cena / 0,85 + 0,20)* | **`1,09 zł/kWh`** | **`1,24 zł/kWh`** | **`1,21 zł/kWh`** | **`0,93 zł/kWh`** |
| **Realny koszt 1 kWh z baterii (BEZ Tarczy)** | **`1,64 zł/kWh`** | **`1,86 zł/kWh`** | **`1,77 zł/kWh`** | **`0,93 zł/kWh`** |
| **Przychód ze sprzedaży (z ×1,23)** | `2,12 zł/kWh` | `2,58 zł/kWh` | `2,39 zł/kWh` | `2,12–2,58 zł/kWh` *(RCE godzinowe)* |
| **Koszt pracy baterii dla wyeksportowanych kWh** | `-90 zł` *(273 kWh)* | `-47 zł` *(134 kWh)* | `-161 zł` *(460 kWh)* | identyczny |
| **Urealniony przychód netto z eksportu** | **`~488 zł`** | **`~299 zł`** | **`~940 zł`** | identyczny |

```mermaid
xychart-beta horizontal
    title "Realny koszt 1 kWh oddanej z baterii (AC->DC->AC 85% + degradacja 0,20 zl/kWh)"
    x-axis ["G13 T3 (ref.)", "P1 (z Tarcza)", "P3 (z Tarcza)", "P2 (z Tarcza)", "P1 (bez Tarczy)", "P3 (bez Tarczy)", "P2 (bez Tarczy)"]
    y-axis "PLN / kWh brutto" 0 --> 2.0
    bar [0.93, 1.09, 1.21, 1.24, 1.64, 1.77, 1.86]
```

---

## 4. Materiał Źródłowy (Zanonimizowane Faktury)

### Przypadek 1 (`1 385,54 kWh` poboru, niska dystrybucja `0,146 zł/kWh`, eksport `273,06 kWh`)
![Zanonimizowana faktura — Przypadek 1](images/case_study_invoices/invoice_case_1.jpg)

### Przypadek 2 (`1 435,20 kWh` poboru, dystrybucja `0,247 zł/kWh`, subskrypcja `30 zł`, eksport `133,88 kWh`)
![Zanonimizowana faktura — Przypadek 2](images/case_study_invoices/invoice_case_2.jpg)

### Przypadek 3 (`406,91 kWh` poboru, dystrybucja `0,250 zł/kWh`, eksport `460,42 kWh`)
![Zanonimizowana faktura — Przypadek 3](images/case_study_invoices/invoice_case_3.jpg)

---

## 5. Obiektywne Wnioski Inżynierskie (Fakty bez Oceniania Taryf)

1. **Taryfa dystrybucyjna ma ogromny wpływ na wynik końcowy:**
   * Porównanie Przypadku 1 (`0,146 zł/kWh` dystrybucji) i Przypadku 2 (`0,247 zł/kWh`) przy niemal identycznym wolumenie (`~1 400 kWh`) pokazuje **`152 zł` różnicy w jednym miesiącu** wynikającej wyłącznie z dopasowania profilu poboru do tanich stref dystrybucyjnych OSD (np. strefa T3 w G13).
2. **Sprzedaż w wieczornych szczytach cenowych (`2,10 – 2,58 zł/kWh`) broni się ekonomicznie nawet po urealnieniu:**
   * Łączny koszt strat konwersji i degradacji (`~0,33 – 0,35 zł/kWh`) stanowi ok. `14–16%` wartości sprzedaży w pikach. Pozostaje **`1,75 – 2,23 zł/kWh`** wartości netto zasilającej depozyt. Warto pamiętać, że rozliczenie godzinowe RCE przy eksporcie zależy od wybranego modelu rozliczenia prosumenta (RCE godzinowe vs RCEm), a nie wyłącznie od jednego sprzedawcy.
3. **Próg opłacalności ładowania baterii z sieci na własne zużycie:**
   * Przy koszcie zakupu `0,76 – 0,88 zł/kWh` (z tarczą) energia przepuszczona przez magazyn kosztuje realnie **`1,09 – 1,24 zł/kWh`**. Ma to sens wyłącznie wtedy, gdy omija droższe godziny (np. szczyt T2 `1,49 zł/kWh` lub wieczorne piki giełdowe `>1,30 zł/kWh`). Przy płaskiej cenie ~`0,95 zł/kWh` (G11) ładowanie baterii z sieci generuje stratę.
   * W taryfie strefowej z niską doliną (np. G13 T3 `0,62 zł/kWh`) urealniony koszt 1 kWh z baterii wynosi **`0,93 zł/kWh`**, co daje stabilny zysk netto **`+0,56 zł/kWh`** przy omijaniu szczytu T2 (`1,49 zł/kWh`).
4. **Rola mechanizmów umownych — dwie strony medalu:**
   * **Zaleta oferty dynamicznej z aneksem prosumenckim:** Bonus Lojalnościowy rozwiązuje ustawowy problem braku możliwości opłacania dystrybucji z depozytu oraz przepadania niewykorzystanych nadwyżek po 12 miesiącach.
   * **Ryzyko po stronie zakupu:** W sezonie grzewczym (listopad–luty) bez czasowej tarczy cenowej koszt zakupu na wszystkich trzech fakturach wzrósłby do **`1,22 – 1,41 zł/kWh`** brutto (`1,64 – 1,86 zł/kWh` po przejściu przez baterię). Dodatkowo środki w Bonusie Lojalnościowym są powiązane z utrzymaniem aktywnej umowy u tego samego sprzedawcy.

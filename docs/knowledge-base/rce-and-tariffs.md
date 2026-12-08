# Taryfy, Ceny Dynamiczne RCE i Arbitraż

## 1. Czy do korzystania z RCE i arbitrażu prądem trzeba mieć taryfę dynamiczną?

### Kluczowa zasada:
* **Sprzedaż (eksport):** **NIE trzeba mieć taryfy dynamicznej.** Wszyscy prosumenci na net-billingu (instalacje zgłoszone od 1 kwietnia 2022 r.) od 1 lipca 2024 r. są rozliczani na sprzedaży według stawek godzinowych RCE z urzędu. Nawet jeśli kupujesz prąd w taryfie G11 czy G12w, nadwyżki wprowadzone do sieci sprzedajesz po RCE danej godziny.
* **Kupno (ładowanie baterii / zużycie):** **TAK, trzeba mieć taryfę dynamiczną.** Aby kupować prąd z sieci po stawkach giełdowych RCE (np. w dołkach południowych lub nocnych, gdy cena spada blisko zera lub jest ujemna), konieczna jest umowa na taryfę dynamiczną ze sprzedawcą energii oraz licznik zdalnego odczytu (LZO). Na taryfie tradycyjnej (G11, G12, G12w, G13) zawsze płacisz stałą stawkę taryfową za zakupioną kWh.

---

## 2. Główne modele pracy w Smart Storage EMS

### Model A: Taryfa strefowa (G12w / G13) + Net-billing RCE (Brak taryfy dynamicznej)
* **Dla kogo:** Najpopularniejszy, najbezpieczniejszy model w Polsce.
* **Zakup:** Przewidywalny, tani prąd w strefie pozaszczytowej (noc / weekend / południe w G13).
* **Sprzedaż:** Po godzinowych stawkach RCE z PSE.
* **Rola EMS:** 
  1. Ładowanie baterii w taniej strefie taryfowej lub z darmowego PV.
  2. Zasilanie domu w drogiej strefie dziennej/szczytowej (uniknięcie zakupu drogiego prądu).
  3. Eksport do sieci (z PV lub baterii) tylko w godzinach najwyższych stawek RCE (np. szczyt wieczorny 19:00–21:00).
  4. Blokowanie eksportu, gdy RCE jest ujemne lub skrajnie niskie.

### Model B: Pełny Arbitraż Giełdowy (Taryfa Dynamiczna + Net-billing RCE)
* **Dla kogo:** Użytkownicy z LZO i umową na ceny dynamiczne.
* **Zakup:** Po stawkach RCE danej godziny + opłaty dystrybucyjne zmienne.
* **Sprzedaż:** Po stawkach RCE danej godziny.
* **Rola EMS:** 
  1. Ciągły monitoring stawek RCE publikowanych przez PSE (doba naprzód).
  2. Ładowanie baterii w najgłębszych dołkach cenowych.
  3. Rozładowanie na dom lub eksport w szczytach cenowych.
  4. **Warunek opłacalności:** Uwzględnienie całkowitych kosztów cyklu (patrz niżej).

---

## 3. Rzeczywista opłacalność arbitrażu (Matematyka i Pułapki)

Sam spread cenowy na RCE (np. kupno po 20 gr, sprzedaż po 60 gr) **nie oznacza** 40 gr czystego zysku! W algorytmach Smart Storage EMS / EMHASS uwzględniane są:

1. **Sprawność cyklu baterii (Round-Trip Efficiency - RTE):**
   * Realna sprawność falownik + bateria (ładowanie + rozładowanie) to ok. **85% – 88%**.
   * Żeby oddać 1 kWh, trzeba pobrać ~1.15 kWh.
2. **Koszty dystrybucji zmiennej przy poborze:**
   * Do ceny RCE przy zakupie doliczana jest opłata sieciowa zmienna (zależna od OSD, często 0,15 – 0,35 zł/kWh), opłata OZE, kogeneracyjna i akcyza.
   * Przy sprzedaży najczęściej otrzymujesz czyste RCE (bez składników dystrybucyjnych).
3. **Koszt degradacji baterii (LCOS - Levelized Cost of Storage):**
   * Typowy koszt zużycia ogniwa LFP: ok. **0,15 – 0,25 zł na każdą przetoczoną kWh** (przy założeniu żywotności 6000 cykli).
4. **Wzór opłacalności arbitrażu:**
   $$\text{Spread minimalny} = \frac{\text{Cena Zakupu (RCE + dystrybucja)}}{\text{RTE}} + \text{LCOS}$$
   Dopiero gdy cena sprzedaży $RCE_{export}$ przewyższa ten próg, EMS decyduje o fizycznym arbitrażu. W przeciwnym razie bateria oszczędza cykle.

---

## 4. Taryfa G13 vs Ceny Dynamiczne (Wnioski z Case Study)
* Dla domów z dużą pompą ciepła i magazynem energii, **taryfa trójstrefowa G13 (Tauron)** często wygrywa lub remisuje z taryfą dynamiczną pod względem rocznych kosztów, nie niosąc za sobą ryzyka skoków cenowych (tzw. spike'ów cenowych w mroźne, bezwietrzne dni).
* Dynamiczna taryfa jest najbardziej opłacalna przy elastycznym odbiorze (magazyn + EV + inteligentny EMS przesuwający obciążenia).

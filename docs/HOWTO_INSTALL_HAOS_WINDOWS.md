# Kompletny Poradnik Krok po Kroku: Instalacja Home Assistant i Smart Storage EMS (dla początkujących)

Praktyczny, bogato ilustrowany przewodnik dla każdego właściciela falownika i magazynu energii, który chce bezpłatnie i bez ryzyka uruchomić Home Assistant na swoim komputerze, a następnie zainstalować najnowszą wersję integracji **Smart Storage EMS**.

---

## Spis Treści
1. [Dlaczego warto zacząć od testu na własnym komputerze?](#1-dlaczego-warto-zacząć-od-testu-na-własnym-komputerze)
2. [Część I: Przygotowanie plików (Dwa darmowe pobrania)](#część-i-przygotowanie-plików)
3. [Część II: Konfiguracja Maszyny Wirtualnej w VirtualBox](#część-ii-konfiguracja-maszyny-wirtualnej-w-virtualbox)
4. [Część III: Pierwsze Uruchomienie i Logowanie do Home Assistant](#część-iii-pierwsze-uruchomienie-i-logowanie-do-home-assistant)
5. [Część IV: Instalacja integracji Smart Storage EMS (Wersja Beta) przez HACS](#część-iv-instalacja-integracji-smart-storage-ems-wersja-beta-przez-hacs)
6. [Część V: Pierwsze uruchomienie Kreatora Falownika](#część-v-pierwsze-uruchomienie-kreatora-falownika)
7. [Część VI: Bezpieczne testy „na sucho” i kolejny krok](#część-vi-bezpieczne-testy-na-sucho-i-kolejny-krok)

---

## 1. Dlaczego warto zacząć od testu na własnym komputerze?

Wielu właścicieli instalacji fotowoltaicznych i magazynów energii odkłada wdrożenie Home Assistanta z obawy przed skomplikowaną konfiguracją Linuksa lub koniecznością zakupu w ciemno dodatkowego sprzętu (terminala czy minikomputera).

Dzięki darmowemu programowi **VirtualBox** możesz postawić oficjalny system **Home Assistant OS (HAOS)** na swoim domowym laptopie lub komputerze stacjonarnym w 15 minut:
* **0 zł wydatków na start** – korzystasz wyłącznie z darmowego, oficjalnego oprogramowania.
* **100% bezpieczeństwa** – system działa w odizolowanym wirtualnym środowisku, nie modyfikując plików Twojego Windowsa czy macOS.
* **Pełna widoczność urządzeń domowych** – zmostkowana karta sieciowa sprawia, że Home Assistant otrzymuje własny adres IP w Twojej sieci domowej i od razu widzi Twój falownik, licznik energii czy dongle ESPHome.
* **Banalna migracja w przyszłości** – gdy przekonasz się do systemu, całą konfigurację przeniesiesz jednym plikiem kopii zapasowej (*Backup*) na stały terminal pracujący całą dobę.

---

## Część I: Przygotowanie plików

Zanim przejdziesz do tworzenia maszyny, pobierz na swój dysk dwa darmowe pliki:

1. **Oracle VM VirtualBox:**
   * Wejdź na oficjalną stronę: [https://www.virtualbox.org/wiki/Downloads](https://www.virtualbox.org/wiki/Downloads)
   * Pobierz instalator dla swojego systemu (np. *Windows hosts* lub *macOS / Intel / Apple silicon*).
   * Zainstaluj program ze standardowymi ustawieniami.
2. **Oficjalny wirtualny dysk Home Assistant OS (HAOS):**
   * Wejdź na oficjalną stronę pobierania: [https://www.home-assistant.io/installation/windows](https://www.home-assistant.io/installation/windows)
   * W sekcji instalacji wirtualnej pobierz gotowy obraz **VirtualBox (.vdi)** (plik `haos_ova-XX.X.vdi.zip`).
   * **Rozpakuj pobrany plik ZIP** do bezpiecznego, stałego folderu na dysku (np. `C:\HomeAssistant\haos_ova-XX.X.vdi`).

---

## Część II: Konfiguracja Maszyny Wirtualnej w VirtualBox

### Krok 1: Utworzenie nowej maszyny
Otwórz program VirtualBox i kliknij niebieską ikonę **Nowa (New)** na górnym pasku narzędzi.
* **VM Name (Nazwa):** Wpisz np. `HA-testowy` lub `Home Assistant`.
* **VM Folder (Folder maszyny):** Pozostaw domyślny lub wskaż własny katalog.
* **ISO Image (Obraz ISO):** Pozostaw puste (`<nie wybrano>`).
* **OS (System operacyjny):** Wybierz `Linux`.
* **OS Distribution (Dystrybucja):** Wybierz `Other Linux`.
* **OS Version (Wersja):** Wybierz `Other Linux (64-bit)` (lub wersję ARM dla komputerów Apple Silicon).

![Krok 1 - Nowa Maszyna Wirtualna](images/tutorial/01-vbox-new-vm.png)

Kliknij niebieski przycisk **Dalej (Next)**.

---

### Krok 2: Przydział pamięci RAM, procesorów i włączenie EFI
W oknie specyfikacji sprzętu wirtualnego:
* **Base Memory (Pamięć RAM):** Ustaw minimum `2048 MB` (2 GB). Jeśli Twój komputer ma 8 GB RAM lub więcej, zalecamy `4096 MB` (4 GB).
* **Number of CPUs (Procesory):** Przydziel `2 procesory` (2 vCPU).
* **Use EFI (Włącz EFI):** **Koniecznie zaznacz to pole wyboru!** Dysk Home Assistant OS posiada nowoczesny bootloader UEFI. Bez zaznaczenia tej opcji system nie wystartuje.

![Krok 2 - Pamięć, Procesor i EFI](images/tutorial/02-vbox-hardware-efi.png)

Kliknij **Dalej (Next)**.

---

### Krok 3: Podsumowanie kreatora
Sprawdź podsumowanie konfiguracji (RAM: 2048 MB, Procesory: 2, Use EFI: true) i kliknij **Zakończ (Finish)**.

![Krok 3 - Podsumowanie konfiguracji](images/tutorial/03-vbox-summary.png)

---

### Krok 4: Wejście w Ustawienia maszyny
Maszyna pojawi się na liście po lewej stronie ze statusem *Wyłączona*. Zaznacz ją i kliknij żółtą ikonę **Ustawienia (Settings)** na górnym pasku.

![Krok 4 - Menu Ustawienia](images/tutorial/04-vbox-settings-menu.png)

---

### Krok 5: Zmostkowanie karty sieciowej (Kluczowy krok!)
Domyślnie VirtualBox ustawia sieć w trybie NAT (izolując maszynę od Twojego domu). Aby Home Assistant widział Twój falownik, licznik energii i dongle w sieci LAN:
1. W oknie ustawień przejdź do zakładki **Sieć (Network)** -> **Karta 1**.
2. Upewnij się, że zaznaczono *Włącz kartę sieciową*.
3. Zmień opcję **Podłączona do:** z `NAT` na **Mostkowana karta sieciowa (bridged)**.

![Krok 5 - Mostkowana karta sieciowa](images/tutorial/05-vbox-network-bridged.png)

W polu *Nazwa* upewnij się, że wybrana jest Twoja faktyczna karta sieciowa (karta Wi-Fi lub przewodowa Ethernet, przez którą komputer łączy się z domowym routerem). 

Po zatwierdzeniu w podsumowaniu sieci zobaczysz wpis wskazujący na mostkowanie z Twoją domową siecią:

![Krok 5b - Zapisane ustawienia sieci](images/tutorial/06-vbox-network-saved.png)

---

### Krok 6: Podpięcie pobranego dysku Home Assistant OS (.vdi)
1. W ustawieniach maszyny przejdź do zakładki **Pamięć (Storage)**.
2. Zaznacz kontroler dysków i kliknij ikonę dodawania dysku twardego lub wybierz opcję **Wybierz plik dysku...** *(Choose a disk file...)*.

![Krok 6a - Wybór pliku dysku](images/tutorial/07-vbox-storage-select-disk.png)

3. Wskaż rozpakowany wcześniej plik `haos_ova-XX.X.vdi` (lub odpowiednik ARM).
4. Po dodaniu dysku upewnij się, że jest on przypisany do kontrolera jako główny dysk rozruchowy:

![Krok 6b - Dysk podpięty poprawnie](images/tutorial/08-vbox-storage-disk-attached.png)

5. Kliknij **OK**, aby zapisać wszystkie zmiany.

---

## Część III: Pierwsze Uruchomienie i Logowanie do Home Assistant

### Krok 7: Start maszyny i otwarcie w przeglądarce
1. Zaznacz maszynę i kliknij zieloną strzałkę **Uruchom (Start)**.
2. W oknie konsoli pojawi się proces ładowania jądra Linuksa. Po około 1–2 minutach wyświetli się powitanie oraz przypisany adres IP (np. `192.168.1.XXX`).
3. Zminimalizuj okno VirtualBox (maszyna musi działać w tle).
4. Otwórz swoją przeglądarkę (Chrome, Edge, Firefox, Brave) i wpisz w pasku adresu:
   ```text
   http://homeassistant.local:8123
   ```
   *(lub bezpośredni adres IP wyświetlony w konsoli z portem `:8123`, np. `http://192.168.1.100:8123`)*.

![Krok 7 - Wpisanie adresu w przeglądarce](images/tutorial/09-browser-enter-ip.png)

---

### Krok 8: Ekran powitalny
W przeglądarce otworzy się oficjalny kreator powitalny Home Assistant. Kliknij niebieski przycisk **Stwórz swój inteligentny dom**.

![Krok 8 - Ekran powitalny](images/tutorial/10-ha-welcome-screen.png)

---

### Krok 9: Utworzenie pierwszego konta administratora
Wypełnij formularz użytkownika:
* **Imię:** Twoje imię (np. Jan).
* **Nazwa użytkownika:** Twój login (np. `jan`).
* **Hasło:** Wpisz i potwierdź bezpieczne hasło logowania.

![Krok 9 - Formularz rejestracji konta](images/tutorial/11-ha-create-account.png)

Kliknij **Utwórz konto**.

---

### Krok 10: Opcje analityczne i lokalizacja
W kolejnym kroku możesz dostosować anonimowe udostępnianie danych diagnostycznych (lub pozostawić wyłączone) i kliknąć **Dalej**.

![Krok 10 - Opcje analityki](images/tutorial/12-ha-analytics.png)

---

### Krok 11: Gotowy pulpit główny Home Assistant
Zostaniesz przekierowany do głównego pulpitu nawigacyjnego Home Assistant. Gratulacje! Twój własny, w pełni funkcjonalny serwer automatyki domowej działa lokalnie na Twoim komputerze.

![Krok 11 - Pulpit główny Home Assistant](images/tutorial/13-ha-dashboard-ready.png)

---

## Część IV: Instalacja integracji Smart Storage EMS przez HACS

### Krok 12: Wejście w Katalog społeczności (HACS)
W menu po lewej stronie kliknij **Ustawienia (Settings)**, a następnie wybierz kafelek **Katalog społeczności (HACS / Community)**:

![Krok 12 - Menu Ustawienia i Katalog Społeczności](images/tutorial/14-ha-settings-hacs.png)

---

### Krok 13: Akceptacja regulaminu
Przy pierwszym uruchomieniu HACS wyświetli standardowe ostrzeżenie informujące, że dodatki społeczności są tworzone przez niezależnych deweloperów. Zaznacz pole wyboru **Rozumiem ryzyko i zgadzam się** i kliknij **Kontynuuj**.

![Krok 13 - Regulamin Katalogu Społeczności](images/tutorial/15-hacs-disclaimer.png)

---

### Krok 14: Wyszukanie integracji Smart Storage EMS
W pasku wyszukiwania u góry wpisz:
```text
smart storage ems
```
Na liście wyników pojawi się integracja **Smart Storage EMS** stworzona przez `@jannowakk`. Kliknij w nią:

![Krok 14 - Wyszukanie integracji w HACS](images/tutorial/16-hacs-search-smart-storage.png)

---

### Krok 15: Karta produktu integracji i pobranie najnowszej wersji stabilnej
Zobaczysz oficjalną kartę integracji w HACS z opisem, dokumentacją oraz przyciskiem instalacji:

![Krok 15 - Karta Smart Storage EMS w HACS](images/tutorial/17-hacs-product-page.png)

> [!TIP]
> **Wersja stabilna (`v1.5.x` lub nowsza) zawiera już wszystkie obsługiwane falowniki** (GoodWe, Deye/SunSynk, Hoymiles, FoxESS, Sofar Solar, SolaX) oraz Tryb Obserwatora. Nie musisz już włączać wydań testowych (Beta) — wystarczy kliknąć przycisk **Pobierz / Zainstaluj** (*Download*) i zaakceptować najnowszą wersję stabilną z [Releases (latest)](https://github.com/jannowakk/ha-smart-storage-ems/releases/latest).

Po zakończeniu pobierania Home Assistant poprosi o ponowne uruchomienie systemu (*Restart*), aby załadować nowe moduły Pythona. Zrób restart w **Ustawienia → System → Uruchom ponownie Home Assistant**.

---

## Część V: Pierwsze uruchomienie Kreatora Falownika

> [!IMPORTANT]
> Zanim skonfigurujesz Smart Storage EMS, Twój falownik musi być już widoczny jako encje w Home Assistant (np. przez integrację GoodWe, Solarman, ESPHome, FoxESS Modbus itp.). Jeśli masz falownik **Deye / SunSynk**, zacznij od **Kroku 0** w [Poradniku konfiguracji Deye / SunSynk](INVERTER_DEYE_SETUP.md).

Po zrestartowaniu Home Assistanta przejdź do: **Ustawienia -> Urządzenia oraz usługi -> Dodaj integrację** i wyszukaj **Smart Storage EMS**.

Otworzy się nowoczesny, 2-etapowy kreator konfiguracji:

![Krok 18 - Kreator konfiguracji falownika](images/tutorial/22-ems-wizard-inverter-step1.png)

* **Wybór producenta falownika:** W polu *Typ falownika* wybierz swój model:
  * **GoodWe** (serie ET / ES / EH / Lynx)
  * **Deye / SunSynk / Sol-Ark [BETA]** — 📖 [Poradnik Deye (Solarman + ESPHome)](INVERTER_DEYE_SETUP.md)
  * **Hoymiles HIT-(5–20)L-G3 [BETA]**
  * **Sofar Solar (HYD 3K-6K-ES / EP, HYD-3PH) [BETA]**
  * **FoxESS (H1 / H3 / AIO / KH) [BETA]**
  * **SolaX Power (X1/X3 Hybrid) [BETA]**
  * **Generic / Tryb obserwatora** (dowolny falownik do własnych automatyzacji YAML)
* **Czysty formularz:** Formularz dynamicznie ukryje zbędne pola innych producentów i zapyta Cię wyłącznie o sensory istotne dla Twojej instalacji (SoC baterii, produkcja PV, zużycie domu).

---

### Krok kluczowy: Instalacja silnika optymalizacyjnego EMHASS
Mózgiem analitycznym dla **Smart Storage EMS** jest zaawansowany solver programowania liniowego (MILP) – oficjalny dodatek **EMHASS**. Jest on **niezbędny**, aby system mógł analizować prognozy pogody, stawki taryfowe i ceny dynamiczne oraz profil zużycia Twojego domu, wyliczając na ich podstawie optymalny, 48-godzinny plan pracy baterii.

Szczegółowy przewodnik krok po kroku ze zrzutami ekranu znajdziesz tutaj:
👉 [🧠 Kompletny Poradnik: Instalacja i Konfiguracja Dodatku EMHASS w Home Assistant](HOWTO_INSTALL_EMHASS.md)

---

## Część VI: Bezpieczne testy „na sucho” (Tryb Obserwatora / Dry-Run)

Wielu początkujących użytkowników obawia się, że integracja od razu zacznie przestawiać parametry falownika lub rozładuje baterię w nieodpowiednim momencie.

W **Smart Storage EMS** masz wbudowany **Tryb Obserwatora (Dry-Run)**, który pozwala przetestować cały algorytm w 100% bezpiecznie:

1. W kreatorze konfiguracji (lub w dowolnym momencie przełącznikiem **Tryb Obserwatora** na pulpicie) włącz **`Tryb Obserwatora (Dry-Run)`**.
2. Integracja zbiera wszystkie dane (SoC, PV, zużycie, prognozy, ceny PSE RCE / taryfę), uruchamia EMHASS co 30 minut i rysuje kompletny 48-godzinny plan na karcie `custom:smart-storage-chart-card`, ale **fizycznie blokuje wszelkie komendy zapisu do falownika**.
3. Twój falownik pracuje dokładnie tak jak do tej pory na swoich fabrycznych ustawieniach, a Ty możesz przez kilka dni porównywać decyzje systemu z rzeczywistością.
4. Gdy zweryfikujesz, że sensory i prognozy działają poprawnie, jednym kliknięciem wyłączasz **Tryb Obserwatora** i oddajesz sterowanie w tryb `Auto MPC`.

---

## Co dalej? (Checklista uruchomienia)
1. **Podłącz falownik do Home Assistant** (dla Deye: [Krok 0 w poradniku Deye](INVERTER_DEYE_SETUP.md)).
2. **Zainstaluj i skonfiguruj EMHASS:** [Poradnik EMHASS](HOWTO_INSTALL_EMHASS.md).
3. **Skonfiguruj Smart Storage EMS** (na start z włączonym **Trybem Obserwatora**).
4. **Masz problem na którymś etapie?** Utwórz zgłoszenie w [GitHub Issues](https://github.com/jannowakk/ha-smart-storage-ems/issues/new/choose) — gotowy formularz podpowie, jakie dane załączyć.

---

### Kolejny krok: Przejście z komputera na dedykowany terminal (24/7)
Gdy przekonasz się do możliwości systemu, laptopa możesz odciążyć, kupując poleasingowy, energooszczędny terminal (Thin Client) na Allegro:

| Sprzęt | Przykładowe modele | Realny koszt na Allegro (z zasilaczem i SSD) | Pobór prądu |
| :--- | :--- | :---: | :---: |
| **Terminal Thin Client** | HP T630 | 220 – 320 zł | 5 – 8 W |
| **Nowoczesny Terminal 4-core** | Dell Wyse 5070 / Fujitsu Futro S740 (Celeron J4105) | 350 – 450 zł | 4 – 6 W |
| **Mini PC 1-litr (Core i3/i5)** | Lenovo ThinkCentre M710q / Dell OptiPlex 3050 Micro | 420 – 600 zł | 8 – 15 W |

*(Wskazówka: Zawsze wybieraj oferty kompletne z dedykowanym zasilaczem sieciowym, min. 8 GB RAM i dyskiem SSD).*

**Jak przenieść konfigurację?**
1. Na wirtualnym Home Assistant wchodzisz w: **Ustawienia -> System -> Kopie zapasowe -> Utwórz kopię**.
2. Pobierasz plik `.tar` na dysk.
3. Wgrywasz czysty system HAOS na nowy terminal i podczas pierwszego logowania klikasz **Przywróć z kopii zapasowej**. Cała konfiguracja, sensory, wykresy i integracje wstają w skali 1:1 w kilka minut!

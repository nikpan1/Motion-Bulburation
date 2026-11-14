# S2. Minimalny proof of concept

[English](../../en/development/s2-poc.md)

## Cel i zakres

Zbudować lokalny, odtwarzalny eksperyment, który zamienia parę nagrań przysiadu w kilka wskazówek z możliwą do sprawdzenia podstawą. Porównać bezpośrednią analizę geometryczną, rekonstrukcję biomechaniczną oraz walidację kandydatów korekt. Wykorzystać [pobraną próbkę](../data.md) i [szkic architektury](../architecture.md).

Proponowana pierwsza implementacja korzysta z Pythona, interfejsu wiersza poleceń, gotowego modelu estymacji pozy i statycznego raportu HTML. Każde uruchomienie analizuje wskazaną osobę i powtórzenie. Oba widoki kamer są osobnymi wejściami. Uczenie modeli i platforma internetowa są możliwymi późniejszymi rozszerzeniami.

[Specyfikacja wariantów technicznych](../technical-variants.md) określa ścieżki pozy P1/P2 i gotowe modele OpenSim K1/K2. Kroki S2.1 do S2.20 opisują pierwszy działający pipeline; S2.21 do S2.26 opisują alternatywy i porównania. Sprawdzenia dostępności alternatyw można wykonać wcześnie po przygotowaniu ich zależności. Zaczynamy od dostępnych modeli ciała i OpenSim IK. Własny model pozostaje późniejszą możliwością wymagającą dowodów z tych porównań.

S2 ma charakter rozpoznawczy. Wynikiem są informacje o wykonalności integracji, zachowaniu rekonstrukcji i generowanych wskazówkach na lokalnej próbce. Niezależna ocena trafności korekt oraz większy zbiór do ewaluacji pozwolą później wyciągać wnioski o jakości informacji zwrotnej.

## Instrukcje dla AI wykonującego zadanie

Wykonuj każde zadanie S2 przez kolejnego subagenta, zachowując istniejącą pracę, sprawdzając wynik lokalnie i tworząc osobny commit. Próba uruchomienia AI-DLC napotkała niespójne polecenie wyboru planu; nie opisuj tego przebiegu jako aktywnego procesu AI-DLC. Czytaj specyfikację angielską i synchronizuj dokumentację polską. Kod umieszczaj w `src/motion_bulbulation/`, testy w `tests/`, a wyniki w `data/poc/`.

Każdy krok zaczyna ze statusem `Planned`. Po wykonaniu wpisz lokalizację implementacji, polecenie weryfikacji i jego wynik w polu „Dowód wykonania”. Oznacz krok jako `Done` w obu językach po spełnieniu kryterium ukończenia. Gdy zależność nie działa, zapisz konkretną przyczynę i dotknięte nią porównanie. Dostępne komponenty diagnostyczne można dalej rozwijać na trajektoriach referencyjnych.

Stosuj [audyt samodzielności i zasady wykonania](autonomous-execution.md) dotyczące powierzonych decyzji, domyślnych ustawień eksperymentów, limitów zasobów i obsługi błędów. Wykonuj zadania z gotowymi zależnościami, zamiast traktować numerację jako obowiązkową kolejność. Dostępność modeli sprawdzaj wcześnie. Rutynowe decyzje techniczne należą do AI; obowiązkowe zatwierdzenia procesu lub narzędzi nadal podlegają rzeczywistym zasadom. W razie potrzeby używaj `In progress` i `Blocked`, nie oznaczając częściowych wyników jako `Done`.

## Zasady eksperymentu

- Osobę 4 przeznacz na opracowanie metody, a osobę 5 na małe sprawdzenie na odłożonych danych. Powtórzenia wzorcowe wybierz z części do opracowania metody na podstawie udokumentowanych etykiet poprawności. Przed oceną na odłożonych danych zamroź dobór przypadków i konfigurację. Raportuj wykluczenia wynikające z widoczności lub jakości danych.
- Zachowuj oryginalne indeksy klatek 30 FPS i znaczniki czasu. Przed użyciem danych ustal układy współrzędnych, jednostki, mapowanie stawów i znaczenie czwartej wartości w referencyjnych tablicach 3D.
- Estymacje z obrazu i trajektorie motion capture zapisuj jako odrębne źródła. Trajektorie referencyjne służą jako cel oceny oraz do osobnego przebiegu diagnostycznego. Każdy wynik wskazuje swoje źródło.
- Porównaj B0 z cechami geometrycznymi, B1 z tymi samymi cechami po rekonstrukcji z ograniczeniami oraz B2 rozszerzający B1 o walidację propozycji korekt. W tym porównaniu zachowaj wspólny estymator, wzorzec, progi, dopasowanie czasowe i szablony tekstowe.
- Dopasowanie liniowe i DTW z ograniczeniami porównaj osobno na B0. Podstawową metodę dopasowania wybierz na danych do opracowania metody przed porównaniem B0/B1/B2.
- Do rekonstrukcji i walidacji propozycji używaj tego samego modelu osoby i ograniczeń. Odróżniaj wspólne cechy geometryczne od oryginalnych współrzędnych OpenSim i nie używaj kalibracji mocap w eksperymentach opartych wyłącznie na wideo.
- Początkowe sprawdzenia implementacji wykonuj na przypadkach do opracowania metody. Odłożoną osobę wykorzystaj dopiero w S2.26 po zamrożeniu pełnego protokołu porównań.
- Początkowe wskazówki opisują odchylenia od wybranego wzorca przy jawnych tolerancjach eksperymentalnych. Etykiety poprawności zbioru dotyczą całych powtórzeń. Ich wykorzystanie do zbiorczego sprawdzenia oraz ocenę pojedynczych wskazówek raportuj oddzielnie.

## Kroki implementacyjne

### S2.1. Utworzenie uruchamialnego szkieletu projektu

- **Status** Done. **Zależności** S1.3, S1.4.
- **Zadanie** Utwórz środowisko Pythona, deklarację zależności, pakiet i jeden punkt wejścia CLI przyjmujący konfigurację oraz katalog wyników.
- **Wynik** Pakiet w `src/motion_bulbulation/` i opisane w obu językach polecenia instalacji oraz uruchomienia.
- **Sprawdzenie** Świeże środowisko pozwala zainstalować pakiet i uruchomić pomoc. Błędna ścieżka konfiguracji powoduje komunikat wskazujący sposób poprawy.
- **Dowód wykonania** [Uruchamianie lokalne i weryfikacja](../runtime.md): CPython 3.11.15, świeża instalacja pakietu w `.venv-check`, udana pomoc CLI i poprawna konfiguracja, kod wyjścia 2 dla brakującej konfiguracji oraz 5 testów zakończonych powodzeniem przez `.venv/Scripts/python.exe -m pytest -q`.

### S2.2. Sprawdzenie lokalnego uruchomienia gotowego estymatora

- **Status** Done. **Zależności** S2.1.
- **Zadanie** Zacznij od P1 MediaPipe Full ze specyfikacji wariantów technicznych, sprawdzając aktualne wymagania instalacji, dostępność wag, warunki użycia i wymagania sprzętowe. Uruchom oficjalny minimalny przykład inferencji i opisz ewentualną konieczną zmianę początkowego kandydata.
- **Wynik** Notatka o wykonalności z dokładnym modelem, wagami, rewizją oprogramowania, stawami wyjściowymi, układem współrzędnych i informacją o dostępności użytecznego wyniku 3D.
- **Sprawdzenie** Zapisz rzeczywisty wynik inferencji i czas wykonania. Odnotuj brakujące możliwości 3D lub mapowanie wymagające rozwiązania przed S2.8.
- **Dowód wykonania** [Wykonalność P1](../pose-feasibility.md): `pose-smoke` w `src/motion_bulbulation/pose_smoke.py` przetworzył klatki PM_038 od 130 do 139 na CPU, uzyskując 10/10 póz z 33 punktami obrazu i world, natywny JSON oraz sprawdzoną nakładkę. Inferencja trwała łącznie 0,147 s; podlinkowana notatka zawiera dokładne polecenie, hash wag, wersje, warunki użycia i ograniczenia współrzędnych. Przeszło wszystkich 8 testów.

### S2.3. Audyt pobranej próbki

- **Status** Done. **Zależności** S2.1.
- **Zadanie** Zaimplementuj inwentaryzację nagrań, adnotacji i tablic stawów 30 FPS w trybie odczytu. Sprawdź sumy kontrolne oraz znaczenie indeksów klatek, jednostek, osi i czwartej wartości na podstawie dokumentacji źródłowej.
- **Wynik** `data/poc/audit.json` i dwujęzyczna notatka o formacie danych.
- **Sprawdzenie** Uwzględnij cztery nagrania i 40 adnotacji. Jawnie oznacz brakujące pliki, granice poza zakresem, błędne wartości trajektorii i nierozstrzygnięte znaczenie pól.
- **Dowód wykonania** [Audyt formatu próbki](../data-format.md): `audit-data` zapisało `data/poc/audit.json`; 20 sum kontrolnych, cztery zdekodowane filmy, sześć tablic 30 FPS i 40 anotacji przeszło kontrolę integralności. PM_038 ma 2474 klatki filmu i 2475 klatek trajektorii; jednostki, numeracja i projekcja pozostają jawnymi ostrzeżeniami. Wszystkie 13 testów przeszło.


### S2.4. Ustalenie manifestu eksperymentu

- **Status** Done. **Zależności** S2.3.
- **Zadanie** Zaimplementuj tworzenie manifestu powtórzeń do opracowania metody i odłożonej oceny, wzorców, widoków, wyboru osoby i wykluczeń.
- **Wynik** Manifest do odczytu maszynowego ze stałymi identyfikatorami przypadków i uzasadnieniem wyboru wzorców.
- **Sprawdzenie** Osoby nie przechodzą między częściami podziału. Oba widoki jednego wykonania pozostają razem. Każdy wzorzec i powtórzenie wskazują źródło objęte audytem.
- **Dowód wykonania** [Zamrożony manifest próbki](../experiment-manifest.md): `freeze-manifest` zapisało 80 przypadków z 40 wykonań, cztery wzorce rozwojowe, 33 próby rozwojowe, 34 odłożone i dziewięć jawnych wykluczeń. Ponownie sprawdzono sumy źródeł; wszystkie 18 testów przeszło, w tym odrzucenie zmienionego źródła i kontrola przecieku wzorców.

### S2.5. Odczyt powtórzenia z nagrania

- **Status** Done. **Zależności** S2.4.
- **Zadanie** Zaimplementuj dekodowanie klatek jednego przypadku z manifestu z zachowaniem oryginalnych indeksów i znaczników czasu.
- **Wynik** Moduł odczytu powtórzenia i polecenie kontrolne eksportujące pierwszą oraz ostatnią klatkę.
- **Sprawdzenie** Liczba klatek i granice odpowiadają zweryfikowanej konwencji indeksowania. Dwukrotny odczyt przypadku zwraca identyczne indeksy.
- **Dowód wykonania** [Czytnik powtórzenia](../video-reader.md): `inspect-repetition --case PM_038-r002-c17` zdekodowało 80 klatek (od 201 do 280), zachowało oryginalny czas i potwierdziło identyczne indeksy dwóch odczytów. Sprawdzono obrazy krańcowe. Przetestowano prowizoryczną konwencję filmu; synchronizacja mocap pozostaje nierozstrzygnięta. Wszystkie 24 testy przeszły.

### S2.6. Definicja i walidacja rekordu ruchu

- **Status** Done. **Zależności** S2.1.
- **Zadanie** Zaimplementuj wspólny format trajektorii, nazw stawów, czasu, układu współrzędnych, jednostek, maski braków, źródła i opcjonalnej pewności.
- **Wynik** Serializator i walidator używane przez wszystkie adaptery trajektorii.
- **Sprawdzenie** Zapis i odczyt zachowują wartości oraz metadane. Błędne wymiary, niemonotoniczny czas oraz niezidentyfikowane jednostki lub układy są odrzucane. Brakujące obserwacje pozostają jawne.
- **Dowód wykonania** [Rekord ruchu](../movement-record.md): sprawdzane trajektorie 2D/3D, jawne maski i deklaracje źródła, układu i jednostek przechodzą przez standardowy JSON z zachowaniem brakujących wartości. Przechodzą testy zapisu/odczytu, niepoprawnego schematu i niepewności natywnej; cały zestaw obejmuje 40 poprawnych testów.

### S2.7. Import trajektorii referencyjnych

- **Status** Done. **Zależności** S2.4, S2.6.
- **Zadanie** Dostosuj referencyjne tablice 3D do rekordu ruchu i wybierz powtórzenie wskazane w adnotacji. Importuj referencyjne tablice 2D do E1 tylko po sprawdzeniu tożsamości kamery i konwencji projekcji; w przeciwnym razie zapisz powód niedostępności tej miary.
- **Wynik** Adapter referencji zachowujący pola źródłowe i opis przekształceń.
- **Sprawdzenie** Porównaj wybrane wartości stawów i granice z oryginalnymi tablicami. Zachowaj oznaczenie źródła referencyjnego w wyniku.
- **Dowód wykonania** [Importer referencji](../reference-adapter.md): PM_038-r002-c17 dało osobne 80-klatkowe rekordy natywne 3D i pikselowe 2D. Wszystkie wartości, granice i czwarty składnik 3D odpowiadają dokładnie wycinkowi źródłowemu `[201:281]`; 45 testów przeszło. Import jest wyłącznie diagnostyczny: jednostki, synchronizacja i projekcja pozostają nierozstrzygnięte, więc metryki dokładności względem referencji są niedostępne.

### S2.8. Podłączenie inferencji z wideo do rekordu ruchu

- **Status** Done. **Zależności** S2.2, S2.5, S2.6.
- **Zadanie** Połącz sprawdzony estymator z odczytem powtórzenia. Użyj osoby lub obszaru wskazanego w manifeście i odwzoruj stawy do ustalonego rekordu.
- **Wynik** Adapter estymacji wizualnej z pamięcią wyników zależną od wejścia, modelu i konfiguracji.
- **Sprawdzenie** Przetwórz jedno powtórzenie z części do opracowania metody. Sprawdź osobę na nakładce i zgodność klatek. Zmiana wejścia lub modelu unieważnia pamięć wyników. Określ użyteczne współrzędne 3D i nierozwiązane mapowania.
- **Dowód wykonania** [Adapter obrazu](../pose-adapter.md): `estimate-pose` przetworzył przypadek PM_038-r002-c17 (80 klatek) i wzorzec PM_038-r001-c17 (71 klatek), zachowując 33 punkty obrazu/world i oryginalne czasy. Sprawdzono obie nakładki; powtórne przebiegi trafiły w zweryfikowany cache. Przeszły 53 testy, w tym uszkodzenie cache i odrzucenie zmienionego źródła.

### S2.9. Obliczanie geometrycznych cech ruchu

- **Status** Done. **Zależności** S2.6.
- **Zadanie** Zaimplementuj niewielki wspólny zestaw funkcji cech, początkowo zgięcie lewego i prawego kolana oraz pochylenie tułowia przy dostępnej osi odniesienia. Rozwijaj je na syntetycznych rekordach ruchu; rzeczywiste porównania adapterów wykonaj po udostępnieniu ich wejść.
- **Wynik** Trajektorie cech z definicjami, jednostkami i maskami poprawności dla B0.
- **Sprawdzenie** Znane konfiguracje syntetyczne dają oczekiwane kąty. Przesunięcie i jednolite skalowanie zachowują wartości kątowe. Zdegenerowane segmenty dają nieważną cechę z uzasadnieniem.
- **Dowód wykonania** [Wspólne cechy ruchu](../features.md): `extract-features` zapisał cechy kolan powiązane ze źródłem dla zapisanej próby 80-klatkowej i wzorca 71-klatkowego, z pełnym pokryciem kolan i jawnym wstrzymaniem niezweryfikowanego pochylenia tułowia. Przeszło wszystkich 67 testów, w tym znane kąty, niezmienność przy przesunięciu i skalowaniu, brakujące obserwacje oraz serializacja.

### S2.10. Liniowe dopasowanie czasowe

- **Status** Done. **Zależności** S2.9.
- **Zadanie** Próbkuj każde powtórzenie według znormalizowanego postępu, zachowując mapowanie do oryginalnych klatek.
- **Wynik** Prosta bazowa metoda dopasowania i różnice sparowanych cech.
- **Sprawdzenie** Sekwencja porównana ze sobą daje pomijalną różnicę. Jej jednolicie rozciągnięta w czasie kopia zostaje dopasowana z zachowaniem pierwotnego czasu trwania.
- **Dowód wykonania** [Dopasowanie czasowe](../alignment.md): `align-linear` zapisał rzeczywistą parę na 101 próbkach z oryginalnymi długościami, czasem, granicami klatek i wagami. Oba kolana mają 101 poprawnych par; brak opcjonalnej cechy tułowia jest jawny. Przeszło wszystkich 80 testów, w tym dopasowanie do siebie, równomierne rozciągnięcie czasu i brak interpolacji przez brakujące obserwacje lub klatki.

### S2.11. Dopasowanie DTW z ograniczeniami

- **Status** Done. **Zależności** S2.10.
- **Zadanie** Dodaj monotoniczne dopasowanie z ograniczonym zakresem, oparte na tych samych poprawnych cechach i jawnej regule obsługi braków.
- **Wynik** Ścieżka DTW, pary klatek i diagnostyka dopasowania.
- **Sprawdzenie** Zweryfikuj identyczne i zmienione czasowo sekwencje syntetyczne. Niemożliwa ścieżka lub zbyt mało poprawnych obserwacji daje jawny błąd.
- **Dowód wykonania** [Ograniczone DTW](../alignment.md#ograniczone-dtw): `align-dtw` przetworzył parę rozwojową dla promieni 5, 10 i 15, zapisując monotoniczne ścieżki, mapowania klatek i diagnostykę w `data/poc/runs/s2-11/`. Stały koszt kolan pomija niedostępne dane tułowia; luki dają jawny błąd. Przeszło wszystkich 95 testów, w tym nieliniowe odkształcenie czasu, deterministyczne remisy i luki źródłowe ukryte przez próbkowanie.

### S2.12. Import pierwszego gotowego modelu biomechanicznego

- **Status** Done. **Zależności** S2.1, S2.6.
- **Zadanie** Wczytaj K1 `Rajagopal2016.osim` w OpenSim. Zapisz sumę kontrolną zasobu, segmenty, definicje współrzędnych, zakresy, blokady i więzy sprzęgające. Określ miejsca na modelu odpowiadające wspólnym obserwacjom z obrazu i udostępnij kinematykę prostą przez adapter.
- **Wynik** Wersjonowana konfiguracja modelu, mapowanie obserwacji i polecenie zamieniające współrzędne modelu na pozycje punktów.
- **Sprawdzenie** Model wczytuje się i oblicza znane konfiguracje neutralną oraz zgiętą. Sprawdź jednostki, miejsca obserwacji i rzeczywiste działanie ograniczeń na danych syntetycznych; zapisz nieobsługiwane współrzędne.
- **Dowód wykonania** [Weryfikacja modelu K1](../opensim-model.md): OpenSim 4.6 wczytał przypięty Rajagopal2016, zinwentaryzował 22 bryły, 39 współrzędnych i dwa sprzężenia oraz zapisał konfiguracje neutralną/zgiętą i próby ograniczeń w `data/poc/runs/s2-12/`. Natywne 0/1 rad kolana dało geometryczne zgięcie 1,049/56,849 stopnia. Wszystkie 109 testów przeszło.

### S2.13. Dopasowanie modelu kinematycznego do trajektorii

- **Status** Done. **Zależności** S2.8, S2.9, S2.12.
- **Zadanie** Przeskaluj K1 raz dla osoby według reguły kalibracji wyłącznie z wejścia i uruchom OpenSim IK na tych samych wspólnych obserwacjach co B0. Zachowaj skalowany model jako R1. Zapisuj mapowanie, wagi, blokady, reszty i niepowodzenia; nie zakładaj wbudowanej regularyzacji czasowej. Wspólne cechy B1 oblicz z odtworzonych punktów, a oryginalne współrzędne modelu zachowaj osobno.
- **Wynik** Dopasowane trajektorie i wspólne cechy dla B1.
- **Sprawdzenie** Odtwórz obserwowalne współrzędne znanej pozy modelu z obserwacji syntetycznych w zadanej tolerancji. Opisz niejednoznaczne współrzędne i sprawdź ograniczenia. Raportuj nieudane dopasowania, zweryfikuj stałą skalę osoby i geometrię lokalnych punktów brył oraz opisz zmienność odległości między środkami stawów wynikającą z oryginalnego modelu podczas rzeczywistego powtórzenia rozwojowego.
- **Dowód wykonania** [Natywne IK i stały R1](../opensim-ik.md): jedna skala 0,97800663 z wejścia w `data/poc/person-models/p4-k1-native/` pozwoliła dopasować 71/71 klatek wzorca i 80/80 próby z tą samą sumą modelu. Syntetyczne odtworzenie współrzędnych spełniło tolerancję 1e-3 rad/m; geometria punktów pozostała stała przy zachowaniu natywnych przesunięć kolana. Końcowe ścieżki i reszty są w `data/poc/runs/s2-13/summary.json`. Wszystkie 117 testów przeszło.

### S2.14. Konfiguracja kontrolowanych porównań

- **Status** Done. **Zależności** S2.11, S2.13.
- **Zadanie** Dodaj przełączniki B0/B1 i dopasowania liniowego/DTW. Wybierz podstawowe dopasowanie na danych do opracowania metody i zamroź konfigurację do porównania biomechaniki.
- **Wynik** Konfiguracja porównania i zapisana para dopasowanych rekordów cech B0/B1.
- **Sprawdzenie** Sprawdź, że zmieniają się wyłącznie zadeklarowane ustawienia wariantu. Zapisz obie ścieżki dopasowania i wskaż zmiany korespondencji wynikające z rekonstrukcji.
- **Dowód wykonania** [Kontrolowane porównania](../comparison.md): utrwalony `configs/comparison.json` zachowuje A0=linear101 na podstawie danych rozwojowych. Osiem rzeczywistych przebiegów B0/B1 potwierdziło identyczne pochodzenie i czas obserwacji oraz ten sam R1; DTW zmieniło dopasowania wzorca dla 23/31/34 wierszy siatki przy promieniach 5/10/15, a ścieżki A0 pozostały identyczne. Wyniki zapisano w `data/poc/runs/s2-14/`. Wszystkie 126 testów przeszło na lokalnym hoście po błędzie DLL OpenSim występującym wyłącznie w sandboxie.

### S2.15. Generowanie jednego rodzaju propozycji korekty

- **Status** Done. **Zależności** S2.10.
- **Zadanie** Zaimplementuj regułę odchylenia zgięcia kolana w okolicy najgłębszej fazy przysiadu. Użyj konfigurowalnej tolerancji i wskaż stronę, fazę, wartość obserwowaną, wzorcową i sugerowany kierunek.
- **Wynik** Ustrukturyzowany rekord propozycji z podstawą i identyfikatorem reguły.
- **Sprawdzenie** Kontrolowane różnice cech wywołują oczekiwany kierunek. Wartości w tolerancji lub niewiarygodne fazy dają brak propozycji z zapisanym powodem.
- **Dowód wykonania** [Kandydaci korekt względem wzorca](../corrections.md): ta sama reguła wygenerowała kandydatów B0/B1 z oryginalnych klatek 240-244, z odtwarzalnymi granicami/wagami wzorca oraz osobnymi średnimi okna i wartościami środka. Sześć rzeczywistych przebiegów obejmuje tolerancje 5/10/15 w `data/poc/runs/s2-15/`. Na hoście przeszło 138 testów, w tym kierunek, granica tolerancji, niewiarygodne fazy, luki, wariant jednostronny, mapowanie DTW i odrzucanie niezgodnego pochodzenia.

### S2.16. Walidacja propozycji korekt

- **Status** Done. **Zależności** S2.13, S2.15.
- **Zadanie** Odwzoruj proponowaną zmianę cechy na zmianę współrzędnej modelu, używając ponownie R1 danej osoby. Przelicz cechy i sprawdź uzyskaną konfigurację względem zadeklarowanych ograniczeń. Dodaj B2 przez przyjęcie lub odrzucenie propozycji B1, z tą samą regułą szeregowania. Zapisz efekty sprzężone i nieobsługiwane sprawdzenia.
- **Wynik** Rezultat walidacji z proponowaną konfiguracją, wynikiem sprawdzenia ograniczeń i uzasadnieniem.
- **Sprawdzenie** Syntetyczna propozycja przekraczająca ograniczenie jest odrzucana, a dopuszczalna przechodzi. B1 i B2 mają wspólne generowanie propozycji. Raportuj wielkość proponowanej zmiany.
- **Dowód wykonania** [Walidacja propozycji przez model natywny](../correction-validation.md) filtruje niezmienione propozycje B1 z zamrożonym R1 i niezależnie sprawdza pięcioklatkową realizację geometryczną, zakresy, blokady i sprzężenia. Obie rzeczywiste propozycje przeszły (-27,514 i -23,360 stopnia); kontrolowane realizacje poza zakresem i niejednoznaczne odfiltrowano. Artefakty: `data/poc/runs/s2-16/`. Przeszło 148 testów na hoście; brak obsługi kontaktu i połączonych korekt pozostaje jawny.

### S2.17. Tworzenie komunikatów z zapisanych przesłanek

- **Status** Done. **Zależności** S2.15.
- **Zadanie** Utwórz krótkie deterministyczne szablony tekstowe dla sugestii B0/B1, wyników walidacji B2 i przypadków z niewystarczającymi przesłankami. Sprawdź formatowanie na jawnie syntetycznych rekordach propozycji przed udostępnieniem rzeczywistej walidacji.
- **Wynik** Komunikat powiązany z propozycją, regułą, pomiarami i wynikiem walidacji.
- **Sprawdzenie** Wszystkie wartości i powody w tekście odpowiadają rekordom źródłowym. Odrzucona propozycja nie może pojawić się jako przyjęta wskazówka.
- **Dowód wykonania** [Deterministyczne wskazówki](../feedback.md): `render-feedback` zapisał dwujęzyczne rekordy i tekst B0/B1/B2 w `data/poc/runs/s2-17/`, z dokładnymi powiązaniami kandydata/walidacji i przemieszczeniami punktów modelu. Odrzucone lub niejednoznaczne wyniki nie mogą być pokazane jako zaakceptowane sugestie. Przeszło wszystkich 162 testów na hoście, w tym 14 kontroli wartości, pochodzenia, filtrowania statusów i języków eksportu.

### S2.18. Eksport raportu jednego przypadku

- **Status** Done. **Zależności** S2.5, S2.8, S2.10, S2.17.
- **Zadanie** Wygeneruj statyczny raport HTML z klatkami wzorca i wejścia, wykresami cech, dopasowanymi momentami, wskazówkami i ich zapisanymi podstawami. Najpierw sprawdź rzeczywisty przypadek B0 i jawnie pokaż niedostępne wyniki biomechaniki; rzeczywiste rekordy B1/B2 zintegruj w S2.19.
- **Wynik** Lokalny raport przypadku w `data/poc/runs/`.
- **Sprawdzenie** Otwórz raport i sprawdź wykresy, obrazy, odnośniki do przesłanek oraz zgodność oznaczeń klatek z manifestem.
- **Dowód wykonania** [Statyczny raport przypadku](../case-report.md): `export-report` w `src/motion_bulbulation/report.py` wyeksportował rzeczywisty przypadek B0 do `data/poc/runs/s2-18/` z dwujęzycznym HTML, dokładnym tekstem wskazówek, oryginalnymi klatkami, wykresami cech i lokalnymi dowodami JSON. Obie pełne strony obejrzano po renderowaniu w Edge headless; działają 32 odsyłacze na język, a wszystkie 11 PNG dokładnie odpowiada ponownemu odczytowi wideo. B1/B2 są jawnie nieobecne. `.venv/Scripts/python.exe -m pytest -q` przeszedł wszystkie 182 testy na hoście po błędzie DLL OpenSim w piaskownicy.

### S2.19. Odtwarzalne uruchomienie całej próbki

- **Status** Done. **Zależności** S2.4, S2.14, S2.16, S2.18.
- **Zadanie** Dodaj polecenie zbiorcze dla manifestu i wariantów B0/B1/B2 z jawnym filtrem części danych. Najpierw wykonaj część do opracowania metody, a porównanie na odłożonych danych pozostaw do S2.26. Oddzielnie oznaczaj wyniki diagnostyczne z trajektorii referencyjnych i wyniki z wejścia wideo.
- **Wynik** Raporty przypadków i podsumowanie maszynowe zapisujące konfigurację, czasy, błędy i wstrzymane wskazówki.
- **Sprawdzenie** Każdy przypadek z wybranej części ma wynik. Sprawdź przekazanie rzeczywistych rekordów B1/B2 do raportu z właściwym źródłem i statusem walidacji. Ponowne uruchomienie używa poprawnie zapisanej inferencji. Błąd jednego przypadku jest odnotowany, a pozostałe kończą się; przebieg na części do opracowania metody nie czyta odłożonych danych referencyjnych do oceny.
- **Dowód wykonania** [Runner serii rozwojowej](../batch-runner.md): `run-batch` utworzył wszystkie 40 wyników rozwojowych, w tym 33 raporty ocenianych prób (31 pełnych B0/B1/B2 i 2 jawnie częściowe) oraz 33 osobno oznaczone diagnostyki referencyjne. Pierwsza seria: 474,74 s z częściowym użyciem pamięci podręcznej; identyczne powtórzenie: 69,77 s, trafienia 66/66 pozy, 66/66 IK i 31/31 walidacji. `data/poc/runs/s2-19/` zawiera dwujęzyczne indeksy, raporty prób, zamrożoną konfigurację, zachowane pierwsze podsumowanie i weryfikację 5304 odnośników oraz niezmienionych dowodów B1/B2. Sprawdzono wizualnie raporty zaakceptowanych i wstrzymanych wskazówek oraz wynik częściowy. Wszystkie 189 testów na hoście zaliczono, w tym kontynuację po błędzie i przekroczeniu czasu oraz izolację danych odłożonych.

### S2.20. Porównanie wyników i wybór kolejnego eksperymentu

- **Status** Done. **Zależności** S2.19.
- **Zadanie** Podsumuj czas, pokrycie, reszty rekonstrukcji, naruszenia ograniczeń, zmiany propozycji i zgodność tekstu z przesłankami na części do opracowania metody. Porównaj wspólne cechy stawów z trajektoriami referencyjnymi według opisanych konwencji. Wskaż zmiany integracji potrzebne przed eksperymentami z alternatywnymi komponentami.
- **Wynik** Dwujęzyczny `poc-results.md` z przykładami i uzasadnioną propozycją kontynuowania, zmiany lub zakończenia obecnego podejścia.
- **Sprawdzenie** Każda podana wartość wskazuje zapis uruchomienia. Pokaż poprawę, pogorszenie lub brak zmiany zgodnie z rzeczywistymi obserwacjami oraz przypadki niepowodzeń. Wskaż, co pozostaje niesprawdzone w zakresie trafności korekt.
- **Dowód wykonania** [Wyniki rozwojowe](../poc-results.md) i `summarize-results` odtwarzają `data/poc/runs/s2-20/results.json` z 765 artefaktów ze skrótami: 33 przypadki widoków / 18 fizycznych wykonań, czasy pierwszej serii i powtórzenia, 2665/2901 zrekonstruowanych klatek prób, zadeklarowane kontrole ograniczeń, zmiany dopasowanych propozycji i 350 dokładnie odtworzonych tekstów PL/EN. Prowizoryczna diagnostyka kątów natywnych na wspólnej masce nie jest zweryfikowaną dokładnością; podstawowe miary względem prawdy referencyjnej pozostają null. Przypadki kompletne, wstrzymane i nieudane uzasadniają kontynuację z dopracowaniem jednostek/skali, pokrycia i zakresu walidacji. Wszystkie 196 testów na hoście zaliczono, w tym agregację nieudanych etapów i integralność dowodów.

### S2.21. Uruchomienie drugiej ścieżki estymacji pozy

- **Status** Done. **Zależności** S2.1.
- **Zadanie** Pobierz i wstępnie uruchom P2, YOLO26s Pose oraz wskazane wagi MotionBERT, w odpowiednim środowisku. Zapisz dokładne zasoby, rewizje, format wejścia i konwencje wyjścia.
- **Wynik** Notatka wykonalności i oryginalne wyniki inferencji; oficjalny przykład MotionBERT służy do osobnego sprawdzenia etapu odtwarzania 3D.
- **Sprawdzenie** Oba etapy zwracają rzeczywiste wyniki dla opisanych wejść. Zapisz problemy instalacji lub wag jako blokady bez niejawnego zastępowania modelu innym.
- **Dowód wykonania** [Wykonalność P2](../p2-feasibility.md): `p2-smoke --case PM_038-r002-c17` w `p2_smoke.py` i oddzielnym `p2_worker.py` zapisał rzeczywiste detekcje YOLO26s Pose dla 80 klatek, skończony wynik MotionBERT 80 x 17 x 3 przez jawne prowizoryczne mapowanie oraz niezależne uruchomienie oficjalnego `infer_wild.py` na lokalnym syntetycznym wejściu Halpe26 o 16 klatkach. Dokładne zasoby, poprawki, środowiska i czasy zapisano w `data/poc/runs/s2-21/`; nakładki sprawdzono, a skala natywna pozostaje niezweryfikowana. `.venv/Scripts/python.exe -m pytest -q` przeszedł 206 testów na hoście po znanym błędzie DLL OpenSim w sandboxie.

### S2.22. Dodanie drugiego adaptera pozy

- **Status** Done. **Zależności** S2.21, S2.5, S2.6.
- **Zadanie** Zaimplementuj mapowanie COCO do H36M, oznaczenia punktów wyliczonych, normalizację i obsługę okien czasowych dla P2. Zamień wynik na istniejący rekord ruchu.
- **Wynik** Adapter P2 z buforem i nakładką dla wybranego w manifeście przypadku z części do opracowania metody, wspólnego z P1, gdy jest dostępne.
- **Sprawdzenie** Zweryfikuj tożsamość osoby, zgodność klatek, semantykę stawów, jednostki i obsługę braków; zachowaj oryginalne obserwacje i przekształcenia.
- **Dowód wykonania** [Adapter P2](../p2-adapter.md): `estimate-p2` w `p2_adapter.py` i oddzielnym procesie wyeksportował wspólną parę rozwojową z 80/71 wybranymi klatkami, sprawdzonymi ponownymi odczytami pamięci podręcznej i nakładkami. Osobne rekordy COCO17 w pikselach i H36M17 w natywnych jednostkach znormalizowanych zachowują wsparcie punktów pochodnych, maski i dokładne czasy; natywne 3D jest odrzucane przez metryczne IK. Wynik wejścia odpowiada oficjalnemu MotionBERT z S2.21 z maksymalną różnicą 0 przy tolerancji 1e-5. Dowody: `data/poc/runs/s2-22/summary.json`; `.venv/Scripts/python.exe -m pytest -q` przeszedł 228 testów na hoście.

### S2.23. Dodanie drugiego gotowego modelu ciała

- **Status** Done. **Zależności** S2.12.
- **Zadanie** Dodaj K2 `RajagopalLaiUhlrich2023.osim` do adaptera OpenSim, zapisując różnice współrzędnych, ograniczeń i mapowania obserwacji względem K1. Sprawdź import i kinematykę prostą niezależnie od rzeczywistego dopasowania wideo; przy dopasowaniu w S2.25 użyj tej samej zasady skalowania.
- **Wynik** Konfiguracja K2, opisane różnice mapowania i syntetyczne wyniki kinematyki prostej.
- **Sprawdzenie** Wykonaj te same sprawdzenia adaptera co dla K1 i wymień ustawienia, które nie mogą być identyczne. Potwierdź użycie zapisanej sumy kontrolnej zasobu K2.
- **Dowód wykonania** [Natywny model K2 i różnice](../k2-model.md): przeszedł import przypiętego zasobu oraz kinematyka prosta konfiguracji neutralnej/zgiętej i rozszerzonego zakresu 2,3 rad. Wspólny adapter zachowuje natywne różnice dziesięciu zakresów współrzędnych i dwóch przesunięć obserwacji kolana; modele osób K1 i pamięć podręczna pozostają niezmienione. Natywne artefakty: `data/poc/runs/s2-23/`, w tym dokładne porównanie inwentarzy i skrót zasobu. Pełny zestaw na hoście: 243 testy przeszły. Dopasowanie do wideo pozostaje w S2.25.

### S2.24. Porównanie ścieżek estymacji pozy

- **Status** Done. **Zależności** S2.7, S2.8, S2.9, S2.22.
- **Zadanie** Wykonaj E1 na części do opracowania metody, porównując punkty obrazu P1/P2 i kompletne ścieżki 3D ze wspólnymi obserwacjami referencyjnymi bez zmiany ustawień dalszego dopasowania.
- **Wynik** Błędy, pokrycie i czasy dla przypadków z opisanymi przekształceniami do oceny.
- **Sprawdzenie** Użyj tych samych ID przypadków i definicji cech, raportuj wykluczenia i oddziel miary po dopasowaniu podobieństwa. Oznacz porównanie jako dotyczące kompletnych ścieżek pozy, a nie samych detektorów 2D.
- **Dowód wykonania** [Porównanie ścieżek E1](../pose-comparison.md): `compare-pose-routes` w `pose_comparison.py` zamroził reguły ewaluacji i ukończył obie ścieżki dla wszystkich 33 ocenianych widoków rozwojowych i czterech referencyjnych, zachowując trzy wykluczenia. Wartości przypadków, wspólne maski, skróty źródeł, osobna diagnostyka podobieństwa i czasy bieżące/pamięci podręcznej są w `data/poc/runs/s2-24/`; sprawdzono nakładki obu kamer. Podstawowa dokładność GT pozostaje niedostępna. Zgodność kolan agregowana po wykonaniach wynosi 8,497 stopnia na 5 696/5 802 wspólnych obserwacjach z 18 wykonań jednej osoby. `.venv/Scripts/python.exe -m pytest -q` przeszedł 258 testów na hoście.

### S2.25. Porównanie gotowych modeli ciała

- **Status** Done. **Zależności** S2.23, S2.19.
- **Zadanie** Przeskaluj i dopasuj K2 według tej samej reguły wyłącznie z wejścia co K1. Wykonaj E2 przy stałych buforowanych obserwacjach P1 i K1/K2, a następnie B1/B2 dla każdego modelu. Zachowaj wspólne definicje obserwacji, kryteria, dopasowanie i szeregowanie.
- **Wynik** Różnice rekonstrukcji, ograniczeń i propozycji powiązane z wynikami dla modeli.
- **Sprawdzenie** Potwierdź niezmienione sumy kontrolne obserwacji i zapisz nieuniknione różnice adapterów. Porównaj wspólne cechy geometryczne bez zakładania identycznego znaczenia oryginalnych współrzędnych modeli.
- **Dowód wykonania** [Porównanie modeli E2](../model-comparison.md) ukończyło i ponownie zweryfikowało wszystkie 33 oceniane widoki rozwojowe z 37 niezmienionymi zapisanymi rekordami P1 i tą samą polityką kalibracji/solvera/porównania. Oba modele dopasowały 2665/2901 klatek wejścia; K1 wygenerował 40 propozycji, K2 38, wszystkie przyjęte przez własne B2. Jedno okno fazy K2 wstrzymało wskazówki z powodu niepoprawnej obserwacji; oba modele zachowują dwa częściowe przypadki. Artefakty: `data/poc/runs/s2-25/`. Przeszły 263 testy na hoście; dowody/skróty K1 pozostały niezmienione.

### S2.26. Ocena pełnej macierzy wariantów

- **Status** Partial. **Zależności** S2.24, S2.25, S2.20.
- **Zadanie** Zamroź protokół i wykonaj E5 na części do opracowania metody oraz części odłożonej, z osobnym raportowaniem: dwie konfiguracje B0 dla ścieżek pozy i osiem konfiguracji P1/P2 × K1/K2 × B1/B2. Uzupełnij obie wersje `poc-results.md` o wyniki komponentów i całego procesu.
- **Wynik** Dziesięć skonfigurowanych wariantów, manifesty przebiegów, zapisy błędów i uzasadniona propozycja kolejnego kroku.
- **Sprawdzenie** Każdy żądany przypadek/wariant ma wynik, a każda podana wartość wskazuje artefakt. Sprawdź, że odłożone dane referencyjne nie wyznaczały kalibracji ani strojenia; jawnie opisz niewykonane porównania i ograniczenia.
- **Dowód wykonania** [Końcowa macierz](../variant-matrix.md): wszystkie 67 ocenianych widoków DEV/odłożonych ma 670 wyników podstawowych (354 ukończone, 24 błędy, 292 niedostępne) oraz 268 osobno oznaczonych wyników diagnostyki znormalizowanej (wszystkie ukończone). Brak niezależnej kalibracji fizycznej P2 pozostawia 268 wymaganych komórek podstawowych niedostępnych; normalizacja ich nie uzupełnia. Zamrożona kalibracja osoby wyłącznie z wejścia zachowuje tożsamość wejścia P5/wzorca P4. Publiczna weryfikacja CLI zachowała dokładnie wszystkie wyniki przypadków. Przeszły 272 testy na hoście; niezależny audyt zaliczył 1244 sprawdzenia ponownego obliczenia cech, 976 sprawdzeń roli/modelu, 244 dokładne porównania zestawów propozycji B1/B2 i 62 porównania historycznych dowodów propozycji. Oba indeksy językowe sprawdzono wizualnie, a wszystkie 691 odnośników na język działa. Artefakty: `data/poc/runs/s2-26/`. Implementacja i wykonalna ocena są zakończone; akceptacja podstawowa pozostaje Partial.

## Ukończenie S2

Proof of concept przetwarza wideo do raportów z dwiema ścieżkami pozy i dwoma gotowymi modelami ciała, zachowując ten sam estymator w każdym porównaniu B0/B1/B2. Raport obejmuje eksperymenty komponentowe i połączoną macierz. Jeśli wymagana ścieżka nie działa, zapisz blokadę i pozostaw dotknięte kroki oraz S2 jako nieukończone; wykonany wariant bazowy pozostaje użyteczny. Diagnostyka wyłącznie na referencji nie kończy integracji wideo. Zmiany tolerancji lub modelu po ocenie na odłożonych danych wymagają zadeklarowania nowego eksperymentu.

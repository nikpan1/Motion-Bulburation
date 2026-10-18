# 06. PhaseLens — wyjaśnianie różnic po dopasowaniu faz ćwiczenia

**Proponowany temat:** „Generyczne porównywanie demonstracji i wykonania ćwiczeń z rozdzieleniem różnic przestrzennych i czasowych oraz weryfikowalnym uzasadnieniem informacji zwrotnej”.

**Istota pomysłu:** system pokazuje, *który fragment wykonania odpowiada któremu fragmentowi wzorca*, a dopiero potem ocenia różnice. Wyjaśnienie zawiera dwa zsynchronizowane fragmenty, obszar ciała i informację, czy rozbieżność dotyczy przebiegu ruchu, czy jego czasu.

> Status: propozycja pracy i wykonany demonstrator syntetyczny. Nie przeprowadzono jeszcze treningu pełnego modelu wideo, badania użytkowników ani walidacji rehabilitacyjnej. To kierunek rekomendowany jako najlepszy kompromis między ambicją, wykonalnością i bezpośrednim związkiem z pomysłem użytkownika.

## 1. Kontekst i problem

Trener nagrywa ćwiczenie, a użytkownik je powtarza. Zwykłe porównanie klatek w tej samej sekundzie przypisze duży błąd osobie, która rozpoczęła później lub wykonała ruch wolniej. Z kolei bardzo elastyczne dopasowanie czasowe może ukryć rzeczywisty problem: pominiętą pauzę, niewłaściwą kolejność faz albo zbyt gwałtowny powrót. Nawet idealnie zsynchronizowane szkielety nie odpowiadają jeszcze na pytanie, czy różnica jest istotna dla danego zadania.

AIFit pokazuje, że lokalizowany feedback na podstawie porównania z trenerem nie jest nowym zadaniem [S01]. MV-EQA jest szczególnie bliską pracą i musi wejść do porównania metod [S02]. Proponowany wkład dotyczy **jawnego oddzielenia tego, co algorytm wyrównał, od tego, co uznał za odstępstwo**, oraz sprawdzenia transferu na nieznane typy ćwiczeń.

## 2. Cel pracy

Zaprojektować model, który z jednej demonstracji nowego ćwiczenia i wykonania użytkownika tworzy mapę korespondencji faz oraz lokalne, możliwe do zweryfikowania wyjaśnienie różnic. „Jedna demonstracja” oznacza konfigurację podczas użycia; wcześniej encoder uczy się na wielu innych ruchach.

**H1:** rozdzielenie dopasowania i oceny ograniczy fałszywe uwagi wywołane samym tempem bez utraty wykrywania lokalnych odchyleń przestrzennych. **H2:** zachowanie jawnej ścieżki czasowej pozwoli wykrywać odstępstwa czasowe, które giną po samym DTW. Hipotezy zostają odrzucone, jeżeli korzyść znika przy podziale według całych typów ćwiczeń lub wyjaśnienia wskazują niewłaściwe fazy.

Główna zmienna wynikowa to F1 lokalizacji rozbieżności w parze *obszar ciała × przedział fazy*. Drugorzędne: liczba fałszywych komunikatów na poprawne powtórzenie, błąd korespondencji i zgodność interpretacji z ekspertami. Globalny wynik podobieństwa pozostaje pomocniczy.

## 3. Motywacja

Odbiorcą jest trener prowadzący zajęcia zdalne i ćwiczący potrzebujący krótkiego, konkretnego komunikatu. Korzyścią nie jest kolejna ocena „73/100”, lecz możliwość obejrzenia uzasadnienia: „w końcowej części tego powtórzenia Twój ruch tułowia różni się od pokazanego; zobacz te dwa fragmenty”. System może także wyjaśnić, że różnica wynika jedynie z wolniejszego wykonania.

W rehabilitacji tempo bywa częścią zaleceń, dlatego aplikacja nie może automatycznie uznawać każdej zmiany czasu za obojętną. Wzorzec oraz opcjonalny opis celu określają, jakie porównanie jest sensowne. Bez takiej informacji model powinien opisywać różnicę, a nie orzekać o błędzie klinicznym.

## 4. Zakres pracy

MVP obejmuje jedną osobę, statyczną kamerę, ćwiczenia bez kontaktu z drugą osobą i analizę zakończonych powtórzeń. Wejście: dwa filmy RGB z widoczną większością ciała. Wyjście: dopasowanie faz, lokalna mapa różnic, maksymalnie dwie uwagi i stan „brak wystarczających danych”. Ćwiczenie może mieć nową nazwę i nie wymaga dodawania reguły w kodzie.

Nie powstaje klasyfikator, który najpierw rozpoznaje przysiad, a następnie wybiera tabelę kątów. Nazwa ćwiczenia służy wyłącznie do podziału zbioru i raportowania wyników. Relacje stawów, rotacje i prędkości mogą być wejściem sieci; **ich znaczenie dla oceny jest wyuczone**, a nie zakodowane jako próg „kolano poniżej X”.

Rozszerzeniem jest dopasowanie przyczynowe z ograniczonym buforem. Wynik analizy całego filmu nie będzie prezentowany jako wynik uzyskany na żywo, ponieważ korzysta z przyszłych klatek.

## 5. Zastosowana metoda

Encoder grafowo-czasowy przekształca sekwencję pozy w tokeny części ciała. Uczy się korespondencji z augmentacji oraz par demonstracji. TCC i CARL są punktami odniesienia dla uczenia reprezentacji [S03, S04]; soft-DTW umożliwia uczenie metryki wraz z dopasowaniem [S05]. Nie zakłada się, że samo użycie któregoś z tych narzędzi stanowi nowość.

W proponowanej metodzie reprezentacja ma dwie głowy. Pierwsza opisuje fazę, z ograniczoną wrażliwością na globalne tempo. Druga zachowuje różnice wykonania. Wspólna ścieżka monotoniczna wiąże fragmenty obu sekwencji; nie dopasowuje się każdej kończyny całkowicie niezależnie, ponieważ zatarłoby to brak koordynacji. Rozkład możliwych ścieżek opisuje niepewność, zwłaszcza przy symetrycznych ruchach w górę i w dół.

Funkcja kosztu łączy zgodność reprezentacji fazy, karę za nielogiczne przeskoki oraz uczony koszt pominięcia fragmentu. Równolegle model porównuje kształt ruchu po dopasowaniu i przebieg samej ścieżki czasowej. Parametry regularizacji wybiera się na walidacji obejmującej różne ćwiczenia. Ograniczenia biomechaniczne dotyczą ciągłości, spójności długości segmentów i wiarygodności rekonstrukcji; nie definiują poprawnej techniki konkretnego ćwiczenia.

**Wyjaśnialność podlegająca testowi:** system wskazuje fragment wzorca, fragment użytkownika i lokalny wkład do wyniku. Następnie zastępuje wskazany fragment wariantem referencyjnym i ponownie oblicza wynik. Zmiana powinna być większa niż przy zastąpieniu losowego fragmentu tej samej długości. Kontrola obejmuje zgodność po ponownym dopasowaniu: nie wystarczy utrzymywać starej ścieżki i ogłaszać sukces. Jest to test działania modelu, a nie dowód medycznego związku przyczynowego.

## 6. Materiał lub obiekt badań

Fit3D służy do pracy z ruchami i granicami powtórzeń; jego dokumentacja nie daje automatycznie kompletnych etykiet błędów [S12]. FLAG3D poszerza repertuar ruchów do uczenia reprezentacji, ale tekst instrukcji nie zastępuje adnotacji rozbieżności [S14]. KIMORE może stanowić zewnętrzny test domeny rehabilitacyjnej, przy ograniczeniu do pięciu ćwiczeń [S15].

Plan własnego pilotażu: 16 zdrowych dorosłych, 8 wzorców, po 3 powtórzenia w dwóch warunkach tempa; około 768 powtórzeń przed odrzuceniem nagrań. Dwie osoby z przygotowaniem trenerskim oznaczają fazy i istotne różnice na wybranych 240 parach. To plan pozyskania danych, nie zebrana próba. Należy uzyskać zgodę uczestników i ocenę wymaganej procedury uczelnianej. Nie trzeba zlecać niebezpiecznych błędów: kontrolowane perturbacje można tworzyć cyfrowo i analizować osobno.

Podział grupuje wszystkie widoki, powtórzenia i augmentacje jednej sesji. Osobne scenariusze: nieznane osoby w znanych ćwiczeniach, nieznane ćwiczenia oraz wspólnie nowe osoby i ćwiczenia. Referencja testowa jest dozwolonym wejściem, ale jej etykiety jakości nie mogą dostrajać modelu. Badanie 8 ćwiczeń daje pilotaż transferu, nie dowód uniwersalności.

## 7. Najważniejsze wyniki

{{DEMO_RESULTS}}

**Planowane rezultaty pracy:** benchmark par nagrań z lokalnymi adnotacjami, model dopasowania i oceny, raport z błędów oraz interfejs pokazujący dowody. Cel projektowy do zamrożenia przed testem: względne ograniczenie fałszywych uwag od samej zmiany tempa o 20%, przy spadku czułości na błędy przestrzenne nie większym niż 5 punktów procentowych. Te wartości są kryteriami planu, nie osiągniętymi wynikami.

Przedziały ufności należy bootstrapować po osobach i typach ćwiczeń. Raport powinien zawierać również porażki: brak dopasowania, pominięcie fazy, mylenie stron i niestabilne sugestie.

## 8. Wniosek lub wkład pracy

Potencjalny wkład to rozdzielenie podobieństwa wykonania od zgodności tempa wraz z audytowalnym uzasadnieniem. Wartościowa praca może również pokazać, kiedy elastyczne dopasowanie ukrywa błąd i jakie ograniczenie ścieżki temu zapobiega. Nie należy deklarować „pierwszego generycznego trenera AI”; literatura zawiera już bliskie systemy.

## 9. Wizja implementowalnego pipeline i architektury

![Sześć etapów architektury; wejścia i wyjścia opisano poniżej.](../wizualizacje/pipeline.svg)

| Moduł | Wejście → wyjście | Implementacja i kontrola |
|---|---|---|
| Ingest | dwa MP4 → klatki, timestampy, metadane | FFmpeg/OpenCV; wykrycie brakujących klatek |
| Pose adapter | klatki → `T×J×3`, maska, niepewność | gotowy estymator 2D/3D; jawne mapowanie stawów |
| Encoder | ruch → tokeny części ciała i faz | PyTorch; wytrenowane wagi zamrożone przed testem |
| Alignment | dwa ciągi tokenów → ścieżka i alternatywy | soft-DTW w treningu, DTW w MVP inferencji |
| Assessor | ścieżka + tokeny → lokalne różnice | dwie głowy: ruch i czas; kalibracja na walidacji |
| Evidence UI | różnice → JSON + synchronizowany widok | FastAPI i prosty klient WWW; powrót do klatek źródłowych |

Docelowe wywołanie projektowanego CLI: `compare --reference trainer.mp4 --execution user.mp4 --config phase.yaml`. Konfiguracja zawiera wersję szkieletu, checkpoint encodera, politykę lustrzanego odbicia, typ analizy i dopuszczalny koszt pominięcia. Nie zawiera nazwy ćwiczenia jako klucza do zestawu reguł.

Minimalny rekord feedbacku: `reference_interval`, `user_interval`, `body_region`, `difference_type`, `evidence_frames`, `confidence`, `alignment_ambiguity`, `intervention_effect`, `status`. Czas jest w sekundach, faza w przedziale 0–1, współrzędne mają jawny układ i skalę. Nieprzeliczona skala monocularna nie może być podawana jako centymetry.

{{RUN_INSTRUCTIONS}}

## 10. Eksperymenty, ryzyka i plan wykonania

Porównania: resampling liniowy + odległość szkieletów; DTW bez uczenia; encoder kontrastowy + DTW; proponowane dwie głowy; dostępna implementacja MV-EQA lub jawnie oznaczona własna rekonstrukcja. Ablacje usuwają osobno kanał czasu, koszt pominięcia, maskę widoczności i regularizację biomechaniczną.

Testy celowo obejmują skróconą pauzę, inną kolejność faz, obrót kamery, różne proporcje ciała i brak widoczności kończyny. Gdy model myli brak obserwacji z błędem techniki, powinien wstrzymać komunikat. Należy zmierzyć czas od końca powtórzenia do feedbacku, zamiast obiecywać arbitralne FPS.

Plan 20 tygodni: 1–3 audyt danych i bazowy pipeline; 4–7 reprezentacja i dopasowanie; 8–11 adnotacje i głowa oceny; 12–15 eksperymenty; 16–18 interfejs i pilotaż; 19–20 analiza i opis. Budżet orientacyjny: jedna karta 16–24 GB, cache pozy na CPU i 100–300 GB na wybrany podzbiór. Bez GPU można ukończyć baseline i benchmark, ale trening encodera wymaga zawężenia. Najważniejszy punkt kontrolny po tygodniu 4: działające pary nagrań i pomiar błędu dopasowania.

{{FIGURE_DEMO}}

{{BIBLIOGRAPHY}}

## 12. Przykładowe zastosowanie produkcyjne — PhaseLens Coach

**Aplikacja:** portal trenera, który udostępnia własne nagranie referencyjne, a klient odsyła film z telefonu. Po każdym powtórzeniu klient widzi dwa odtwarzacze w tej samej fazie i jedną najistotniejszą różnicę. Kliknięcie „dlaczego?” otwiera krótki fragment i zaznaczenie obszaru ciała. Trener akceptuje albo odrzuca uwagę i może dopisać, że wolne tempo było zamierzone.

Pierwsza wersja obsługuje nagrania po wykonaniu serii. Serwer przechowuje wersję wzorca, kolejkę obliczeń i strukturalne dowody; klient wyświetla podgląd, a nie wewnętrzne parametry modelu. Zmiana wzorca tworzy nową wersję zadania, aby wyniki z różnych instrukcji nie były bezrefleksyjnie porównywane.

Wartość produktu mierzą: odsetek uwag uznanych przez trenera za trafne, czas przeglądu jednej serii i liczba komunikatów wycofanych z powodu błędnego dopasowania. Przed zastosowaniem komercyjnym potrzebne są dane i checkpointy z odpowiednimi prawami; Fit3D ma ograniczenia także dla treningu modeli komercyjnych [S13]. Aplikacja rehabilitacyjna wymaga osobnej walidacji zamierzonego zastosowania. Samo podobieństwo do demonstracji nie jest wynikiem zdrowotnym.

# PhaseLens — wybrany kierunek implementacji

**Status:** wybrany przez autora projektu 18.10.2026. Źródło: koncepcja 06. Plany 1–3 wykonane na poziomie inżynierskim. Plan 4 ma częściową implementację diagnostyczną na danych syntetycznych; bramka dopuszczenia uczonego feedbacku pozostaje otwarta.

[Abstrakt rozwiązania i uruchamialna wizja pipeline'u — Markdown](abstrakt-rozwiazania.md) · [HTML](abstrakt-rozwiazania.html) · [Nagranie demonstracyjne MP4](visualization/phaselens-demo.mp4) · [Praca magisterska w LaTeX-u](thesis/latex/README.md) · [PDF](thesis/latex/phaselens-praca-magisterska.pdf)

**Temat roboczy:** „Generyczne porównywanie demonstracji i wykonania ćwiczeń z rozdzieleniem różnic przestrzennych i czasowych oraz weryfikowalnym uzasadnieniem informacji zwrotnej”.

## Problem i efekt pracy

Trener udostępnia film referencyjny, a użytkownik wykonuje ćwiczenie przed kamerą. PhaseLens ma dopasować odpowiadające sobie fazy obu wykonań, odróżnić różnice ruchu od różnic tempa i wskazać fragmenty uzasadniające uwagę. Sama rozbieżność względem demonstracji nie jest automatycznie błędem techniki ani oceną bezpieczeństwa.

Model nie ma korzystać z ręcznych reguł typu „dla przysiadu sprawdź kąt X”. Reprezentacja i znaczenie różnic będą uczone na zbiorze ruchów; nowe ćwiczenie podczas użycia będzie opisane pojedynczą demonstracją. Generyczność wymaga testu na całych typach ćwiczeń nieobecnych w treningu.

## Zakres pierwszej implementacji

1. Dwa pliki wideo: referencja i wykonanie jednej osoby, z zachowaniem timestampów.
2. Wspólny format estymacji pozy i maski widoczności, z jawnym mapowaniem stawów i jednostkami.
3. Baseline dopasowania faz: resampling oraz DTW; następnie uczona reprezentacja.
4. Oddzielna analiza przebiegu ruchu i ścieżki czasowej, żeby dopasowanie nie ukrywało ważnej pauzy lub pominiętej fazy.
5. Wynik zawierający sparowane przedziały, lokalizację różnicy, jej typ i wiarygodność.
6. Widok dwóch zsynchronizowanych klipów z zaznaczeniem dowodu.

Pierwsza wersja analizuje zakończone powtórzenie. Wariant na żywo wymaga odrębnego, przyczynowego dopasowania i pomiaru opóźnienia. Nie przypisujemy wynikom analizy całego filmu właściwości systemu czasu rzeczywistego.

## Co istnieje już teraz

**Plany 1–3 zostały wykonane dla bramek inżynierskich.** Powstał instalowalny pakiet, kontrakty danych, protokół eksperymentu, audyt podziału, metryki, uruchamialny [ekstraktor pozy 2D z RGB](observation-extraction.md) i [porównywarka offline](comparison-baselines.md) z trzema baseline’ami, maskowanymi różnicami ruchu, osobnym wynikiem czasowym oraz dowodem w klatkach źródłowych. [Bramka Planu 3](evidence/P3-12-baseline-gate.md) przeszła na dwóch fizycznych plikach będących wycinkami **jednego źródłowego nagrania**. Wykonanie z pierwotnego pliku „incorrect” nie zawiera ukończonego powtórzenia i daje jawne wstrzymanie oceny. Powstał też model dwugłowicowy uczony na danych syntetycznych, testy interwencji i renderer dowodów P3. [Bramka Planu 4](evidence/P4-12-learned-feedback-gate.md) nadal jest otwarta: brak zbioru rzeczywistych nagrań z prawami do treningu, etykiet ekspertów i kalibracji feedbacku. Syntetyczne zdarzenie lokalne nie spełniło ustalonego progu IoU, a jeden z trzech seedów modelu pogorszył wynik.

- [Raport Markdown](../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md) i [HTML](../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.html).
- [Research, decyzje i ograniczenia źródeł](../biopose_porownanie_cwiczen/06_fazy_i_roznice/research/historia_analizy_i_researchu.md).
- [Wizja architektury](../biopose_porownanie_cwiczen/06_fazy_i_roznice/wizualizacje/pipeline.svg).
- [Działający demonstrator syntetyczny](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md) oraz [jego metryki](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/wyniki/metryki.json).

Kod demonstratora pozostaje materiałem badawczym. Przy tworzeniu właściwej aplikacji wydzielimy moduły wejścia wideo, estymacji pozy, dopasowania, oceny i prezentacji. Nie należy traktować wszystkich pozostałych koncepcji jako obowiązkowych modułów tej aplikacji.

## Ukończony kamień milowy baseline’ów

Uruchamialny baseline od dwóch lokalnych nagrań do sparowanych klatek i zapisanego wyniku JSON ma:

- jedno udokumentowane polecenie uruchomienia i ustalony format wejścia/wyjścia;
- oznaczenie braków obserwacji oraz jednostek współrzędnych;
- porównanie z resamplingiem bez DTW;
- co najmniej jeden przykład, w którym zmiana tempa nie powoduje pozornej różnicy ruchu;
- osobny przykład, w którym dopasowanie zachowuje lokalne odstępstwo;
- jawne rozróżnienie danych syntetycznych, nagrań pilotażowych i przyszłego benchmarku.

Estymator pozy i reprezentacja 2D są opisane w [decyzji 0002](../decisions/0002-pose-observation-backend.md); komendy, macierz wyników i wizualizacje opisuje [przewodnik porównywarki](comparison-baselines.md). Implementację i granice diagnostyki uczonej opisuje [raport P4](evidence/P4-01-through-P4-11-engineering.md). Pozyskanie zróżnicowanego zbioru oraz walidacja wyjaśnialnego porównania są następnymi zadaniami. W pełnym eksperymencie obowiązuje podział według osób, sesji i typów ćwiczeń oraz kontrola wierności wyjaśnienia przez interwencję.

## Powiązania

- [Plany implementacji 1–10](../../.ai/Development%20Plans/README.md) — po angielsku, z checkpointami do odhaczania przez AI. Nowe plany 6–10 prowadzą przez lokalne GPU RTX 4070 Ti SUPER, rzeczywiste nagrania i uczenie do playgroundu z wyborem filmów i wizualizacją porównania.
- [Decyzja 0001 — wybór PhaseLens](../decisions/0001-wybor-phaselens.md).
- [Katalog wszystkich koncepcji](../README.md).
- [README repozytorium](../../README.md).

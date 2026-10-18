# PhaseLens — wybrany kierunek implementacji

**Status:** wybrany przez autora projektu 18.10.2026. Źródło: koncepcja 06. Plany 1–2 wykonane; porównanie ruchu i wyjaśnialny feedback pozostają do zaimplementowania.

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

**Plany 1–2 zostały wykonane.** Powstał instalowalny pakiet, kontrakty danych, protokół eksperymentu, audyt podziału, metryki i uruchamialny [ekstraktor pozy 2D z RGB](observation-extraction.md). Dwa rzeczywiste filmy są dostępne lokalnie do [testów inżynierskich](evidence/P2-12-observation-gate.md), z [ograniczeniem licencji i zastosowań](data-access-audit.md). Wykonanie opisane w pliku „incorrect” nie zawiera ukończonego powtórzenia. Zbiór treningowy, walidacyjny i zamknięty test nadal nie są zebrane; audyt zwraca `ready: false` dla badań. Kolejnym etapem jest dopasowanie i porównanie faz, nie gotowy system oceny ćwiczeń.

- [Raport Markdown](../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md) i [HTML](../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.html).
- [Research, decyzje i ograniczenia źródeł](../biopose_porownanie_cwiczen/06_fazy_i_roznice/research/historia_analizy_i_researchu.md).
- [Wizja architektury](../biopose_porownanie_cwiczen/06_fazy_i_roznice/wizualizacje/pipeline.svg).
- [Działający demonstrator syntetyczny](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md) oraz [jego metryki](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/wyniki/metryki.json).

Kod demonstratora pozostaje materiałem badawczym. Przy tworzeniu właściwej aplikacji wydzielimy moduły wejścia wideo, estymacji pozy, dopasowania, oceny i prezentacji. Nie należy traktować wszystkich pozostałych koncepcji jako obowiązkowych modułów tej aplikacji.

## Pierwszy kamień milowy następnego etapu

Uruchamialny baseline od dwóch lokalnych nagrań do zsynchronizowanego porównania i zapisanego wyniku JSON. Powinien mieć:

- jedno udokumentowane polecenie uruchomienia i ustalony format wejścia/wyjścia;
- oznaczenie braków obserwacji oraz jednostek współrzędnych;
- porównanie z resamplingiem bez DTW;
- co najmniej jeden przykład, w którym zmiana tempa nie powoduje pozornej różnicy ruchu;
- osobny przykład, w którym dopasowanie zachowuje lokalne odstępstwo;
- jawne rozróżnienie danych syntetycznych, nagrań pilotażowych i przyszłego benchmarku.

Estymator pozy i reprezentacja 2D są opisane w [decyzji 0002](../decisions/0002-pose-observation-backend.md); pozyskanie zróżnicowanego zbioru i rozbudowa do porównania faz są następnymi zadaniami. W pełnym eksperymencie obowiązuje podział według osób, sesji i typów ćwiczeń oraz kontrola wierności wyjaśnienia przez interwencję.

## Powiązania

- [Pięć planów implementacji PoC i pracy magisterskiej](../../.ai/Development%20Plans/README.md) — po angielsku, z checkpointami do odhaczania przez AI.
- [Decyzja 0001 — wybór PhaseLens](../decisions/0001-wybor-phaselens.md).
- [Katalog wszystkich koncepcji](../README.md).
- [README repozytorium](../../README.md).

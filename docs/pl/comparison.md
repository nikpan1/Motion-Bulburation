# Kontrolowane porównanie B0/B1

[English](../en/comparison.md)

S2.14 implementuje `comparison.py` i utrwalony protokół w [`configs/comparison.json`](../../configs/comparison.json). Podstawowym wariantem jest A0, czyli dopasowanie liniowe na 101 próbkach postępu. Początkowe ścieżki DTW z części rozwojowej dochodziły do każdego badanego ograniczenia pasma, a sama minimalizacja różnicy nie potwierdza lepszego dopasowania. Promienie DTW 5/10/15 pozostają wariantami diagnostycznymi. Ten wybór nie korzystał z danych odłożonych.

## Kontrole i przełączniki

`compare_pair` przyjmuje wizualne rekordy B0, opcjonalne rekonstrukcje B1 oraz tożsamości utrwalonych modeli osoby. Sprawdza wzorzec wskazany w manifeście, identyczne wagi/opcje/oprogramowanie estymacji pozy, dokładny `observation_sha256` B1 i źródło obserwacji, niezmienione czasy/indeksy klatek oraz rzeczywiste skróty modeli R1. Próba i wzorzec tej samej osoby muszą używać jednego R1. API może opisać osobne R1 różnych osób, oparte na tym samym modelu bazowym; bieżący przebieg dotyczy wyłącznie uczestnika 4.

Oba warianty wywołują tę samą funkcję `extract_features`. Natywne współrzędne OpenSim pozostają osobno. Zmieniają się wyłącznie zadeklarowana reprezentacja i dopasowanie; każdy przebieg zapisuje wspólny skrót kontrolowanych ustawień. `variants=("B0",)` lub `("B1",)` wybiera reprezentację, a `alignments=("linear",)` lub `("dtw",)` metodę dopasowania. Domyślnie wykonywane są obie reprezentacje z A0 i trzema diagnostycznymi promieniami DTW. B0 może działać bez wejść B1.

`export_comparison` sprawdza rzeczywiste utrwalone pliki modeli, zapisuje obie pary cech, ścieżki dopasowania i podsumowanie oraz kopiuje protokół do katalogu przebiegu. Zmieniony protokół, tożsamość wejść/modeli lub skrót istniejącego wyniku wymaga nowego katalogu eksperymentu. Protokół zapisuje również wcześniej wybrane ustawienia kolejnych kroków: tolerancję kandydata 10 stopni, analizę wrażliwości 5/10/15, okno fazy pięciu oryginalnych klatek i deterministyczne wskazówki; ten krok nie implementuje generowania kandydatów ani tekstu.

## Uruchomienie i dowody

```powershell
$query = 'data/poc/pose/2e83ccca9c195dc6db176bb7cc1979786cdfa5a65bf446a340d03f168d23c20c/world.json'
$reference = 'data/poc/pose/12f986ed45de33f36ea63ca81d5c69bfeb4d9e15a8a83e1cdd93f5bc640ceaaf/world.json'
$fits = (Get-Content data/poc/runs/s2-13/summary.json | ConvertFrom-Json).runs
$queryFit = ($fits | Where-Object case_id -eq 'PM_038-r002-c17').movement_record
$referenceFit = ($fits | Where-Object case_id -eq 'PM_038-r001-c17').movement_record
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-14 compare-variants --query-movement $query --reference-movement $reference --query-reconstruction $queryFit --reference-reconstruction $referenceFit --person-model data/poc/person-models/p4-k1-native
```

Wszystkie osiem konfiguracji wykonano dla tej samej próby 80-klatkowej i wzorca 71-klatkowego. `data/poc/runs/s2-14/summary.json` zapisuje wejścia, modele, skróty i ścieżki wyników; `B0-query-features.json`, `B1-query-features.json` oraz ich odpowiedniki wzorca zawierają wspólne cechy. Każde nazwane dopasowanie ma osobny wynik JSON.

| Dopasowanie | Długość ścieżki B0/B1 | Wiersze siatki próby ze zmienionymi dopasowaniami wzorca po rekonstrukcji |
| --- | ---: | ---: |
| A0 | 101 / 101 | 0 |
| DTW promień 5 | 126 / 118 | 23 |
| DTW promień 10 | 136 / 129 | 31 |
| DTW promień 15 | 143 / 135 | 34 |

Rekonstrukcja zmienia więc zarówno cechy, jak i optymalizowane dopasowanie DTW. A0 zachowuje identyczne powiązania czasowe. Wyniki nie rozstrzygają, czy któraś reprezentacja daje lepsze korekty. Skala z jednej kamery, mapowanie anatomiczne i kierunek grawitacji pozostają niezweryfikowane.

Na lokalnym hoście przeszło wszystkich 126 testów, w tym odrzucanie niezgodnego pochodzenia/czasu/modelu, zadeklarowane przełączniki i kontrola utrwalonych wyników. Początkowa próba w sandboxie nie mogła zainicjalizować biblioteki OpenSim `_simbody`; pełny zestaw testów natywnych wykonano poprawnie poza tą izolacją, bez pomijania testów. `verification.json` zachowuje oba wyniki i dokładny błąd.

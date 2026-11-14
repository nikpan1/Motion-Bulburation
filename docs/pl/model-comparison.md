# E2: istniejące modele ciała przy stałych obserwacjach P1

[English](../en/model-comparison.md)

S2.25 porównuje K1 i K2 przy identycznych zapisanych obserwacjach MediaPipe P1 dla wszystkich 33 ocenianych widoków części do opracowania metody. Cztery widoki wzorcowe dają 37 unikalnych rekordów obserwacji. Skróty nagrań wejściowych i wzorcowych są zamrażane przed dopasowaniem i sprawdzane po nim. Runner nie może ponownie uruchomić estymacji pozy. K1 korzysta bezpośrednio ze zweryfikowanych artefaktów S2.19; K2 ma osobne artefakty rekonstrukcji, propozycji, walidacji i raportów. E2 nie odczytuje odłożonych nagrań ani referencyjnych trajektorii ruchu.

## Stała procedura

Oba modele używają PM_038-r001-c17, oryginalnych klatek 130..144, do kalibracji wyłącznie z wejścia: mediana obustronnego stosunku długości biodro-kolano, jedna skala jednorodna na osobę/model. Skala K1 wynosi 0,978006630, a K2 0,974236734. Różnica wynika z odmiennej natywnej geometrii segmentów przy tym samym wzorze, a nie z dostrajania parametrów. Wagi punktów, blokady współrzędnych, dokładność IK i kryteria reszt, wspólne cechy geometryczne, wyrównanie liniowe A0 ze 101 próbkami, tolerancja C0 10 stopni, pięcioklatkowe okno fazy i ranking pozostają stałe. K2 zachowuje natywne zakresy i przesunięcia obserwacji opisane w [S2.23](k2-model.md).

Skrót obserwacji kalibracyjnej to `89fb69b2c06a9fb8f5c284587b8931fffb90a662d557f816fbdb2d589fe3e933`. Skrót modelu osoby K2 to `929f719b5c3b3882cd9c4eae4db2507dafa2e4e47ee0f7bcac65a4d50d7d3bf9`, a przeskalowanego modelu `3ce276c3718ecf4146d6c73180a402210ec267c2f17851d374c2f2465eae7806`. Istniejący opis, model i pamięć podręczna K1 pozostają niezmienione.

Eksperyment porównuje wspólne geometryczne cechy kolan na sparowanych poprawnych oryginalnych klatkach. Nie traktuje natywnych współrzędnych jako wymiennych wartości cech. W obrębie modelu B2 filtruje dokładnie jego propozycje B1, bez zmiany identyfikatorów i rankingu. Między modelami porównania łączą przypadek i stronę, zachowując zmiany okien fazy, kierunków, rankingu i powodów walidacji. Istniejący limit czasu podprocesu izoluje każdy przypadek; błędy pozostają wynikami zamiast przerywać serię.

## Odtworzenie i dowody

Uruchomienie i weryfikacja zapisanych wyników objęły wszystkie 33 widoki wejściowe, reprezentujące 18 wykonań jednej osoby. Oba modele ukończyły B1/B2 dla 31 widoków; PM_038-r003-c18 i PM_038-r010-c18 pozostały częściowe, ponieważ pokrycie wejścia uniemożliwiło poprawne wyrównanie. Oba przyjęły 2665/2901 klatek wejściowych i 284/284 klatek wzorcowych. Wszystkie wykonane sprawdzenia ograniczeń przeszły; klatki nieobliczone nie są liczone jako poprawne.

| Wynik opisowy | K1 | K2 |
| --- | --- | --- |
| RMS odległości punktów wejścia, natywne m | 0,03341885 | 0,03330648 |
| RMS odległości punktów wzorca, natywne m | 0,03281753 | 0,03262573 |
| Wygenerowane propozycje B1 | 40 | 38 |
| Propozycje przyjęte przez B2 | 40 | 38 |
| Poprawne sprawdzenia klatek propozycji | 200 | 190 |

Dla 5330 sparowanych wartości kolan wejścia średnia bezwzględna różnica geometryczna K1/K2 wyniosła 0,163532 stopnia, a maksymalna 4,965753 stopnia. Wszystkie 38 dopasowanych propozycji zachowało fazę, kierunek i ranking. PM_038-r008-c18 zmieniło się z dwóch propozycji K1 na wstrzymany komunikat K2: K2 wybrał najgłębszą klatkę 895 zamiast 887, a jego okno 893..897 zawiera niepoprawną obserwację. Zamrożona reguła nie przesuwa niewiarygodnego szczytu. To brak użytecznych przesłanek fazy, a nie korekta odrzucona przez ograniczenia modelu. Żadna wygenerowana propozycja żadnego modelu nie została odrzucona przez B2, więc E2 nie wykazało korzyści selekcyjnej tej warstwy walidacji.

Pełny zestaw na hoście przeszedł: **263 testy**. `e2-config.json`, `summary.json` i `first-run-summary.json` w `data/poc/runs/s2-25/` zachowują zamrożone wejścia, obliczone statystyki, błędy przypadków i weryfikację źródeł. Pierwszy przebieg trwał około 346 sekund po kontroli wstępnej; dowody K1 wykorzystano ponownie, a K2 dopasowano, więc nie jest to miarodajne porównanie szybkości modeli.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-25 compare-body-models --batch-dir data/poc/runs/s2-19 --person-model data/poc/person-models/p4-k2-native
```

`model_comparison.run_model_comparison` zamraża `e2-config.json` przed natywnymi dopasowaniami i odrzuca zmianę konfiguracji/dowodów przy ponownym użyciu. `create_person_model(..., model_id="K2")` tworzy K2 według istniejącej polityki kalibracji; domyślny pozostaje K1. Dopasowanie odczytuje wybrany katalog zamrożonego R1. Podsumowanie JSON łączy każdy przypadek/model z obserwacjami, diagnostyką, propozycjami i powodami walidacji; kompletne wejścia raportów B1/B2 są sprawdzane względem pomiarów i deterministycznego tekstu. Raporty K2 znajdują się w `data/poc/runs/s2-25/K2/cases/<case>/report/`, a raporty K1 pozostają w S2.19.

Reszty opisują zgodność z dopasowywanymi obserwacjami wizyjnymi w niezweryfikowanych metrach natywnych. Zmiany propozycji i mniejsze reszty nie potwierdzają większej dokładności anatomicznej ani lepszych wskazówek. Walidacja modelu nie sprawdza kontaktu z podłożem, równowagi, bezpieczeństwa klinicznego ani połączonych korekt. Numeryczne błędy składania/ograniczeń i nieobsługiwane realizacje należy odróżniać od celów nieuzyskanych w ograniczonym przeszukiwaniu. P2 pozostaje poza E2 z powodu braku podstawowej kalibracji metrycznej.

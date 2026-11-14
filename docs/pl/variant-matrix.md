# Końcowa macierz: warianty podstawowe i diagnostyka znormalizowana

[English](../en/variant-matrix.md)

Zamrożony eksperyment S2.26 obejmuje 67 ocenianych widoków: 33 widoki do opracowania metody uczestnika P4 i 34 odłożone widoki P5. Wymaga dziesięciu konfiguracji podstawowych na widok, czyli 670 wyników podstawowych, oraz czterech osobno oznaczonych wariantów diagnostyki znormalizowanej na widok, czyli 268 wyników diagnostycznych. Cztery widoki wzorcowe P4 są używane ponownie; dziewięć wykluczonych widoków pozostaje wynikami metadanych. Widoki nie są niezależnymi uczestnikami ani wykonaniami.

Dziesięć konfiguracji podstawowych to P1-B0, P2-B0 oraz P1/P2 × K1/K2 × B1/B2. Podstawowe komórki modeli P2 pozostają niedostępne z powodu braku niezależnej kalibracji skali fizycznej. Wykonanie diagnostyki znormalizowanej nie uzupełnia tych komórek. S2.26 i pełna akceptacja S2 pozostają zatem **Partial**, nawet jeśli wszystkie wykonalne warianty mają zapisane wyniki.

## Zamrożona polityka i kalibracja

Skrót końcowego protokołu to `fefba99ae2b080251cd604c0012b2e3884d35cde684667f9c07b294fc9236d26`. Zapisano go przed jakąkolwiek inferencją, kalibracją i oceną P5. Utrwala zasoby/opcje pozy, wersje OpenSim/NumPy, skróty modeli natywnych, kalibrację wyłącznie z wejścia, wyrównanie liniowe ze 101 próbkami, próg różnicy 10 stopni, pięć oryginalnych klatek fazy, deterministyczny ranking i niezmienione tolerancje numeryczne walidacji. Etykiety poprawności ani trajektorie motion capture nie wybierają kalibracji i nie dostrajają tych ustawień.

Kalibracja wybiera kwalifikujące się identyfikatory nagrań wizyjnych w porządku leksykograficznym, a następnie pierwsze kolejne 15 klatek z kompletem ośmiu obserwacji kanonicznych i dodatnimi długościami ud. Uzyskany model pozostaje stały między powtórzeniami/widokami tej osoby. Każda rola korzysta z własnego modelu osoby: próby P5 nadal używają wzorcowych nagrań P4 wskazanych w manifeście i modeli wzorcowych P4.

| Osoba i ścieżka | Wybrane nagranie wizyjne | Oryginalne klatki kalibracji |
| --- | --- | --- |
| P4, P1 | PM_038-r001-c17 | 130..144 |
| P4, P2 | PM_038-r001-c17 | 130..144 |
| P5, P1 | PM_043-r007-c17 | 1521..1535 |
| P5, P2 | PM_043-r001-c18 | 335..349 |

Sześć wcześniejszych nagrań P5/P1 z Camera18 nie miało w pełni poprawnego kolejnego okna. Zapisane błędy wiarygodności wejścia wyjaśniają późniejszy wybór kalibracji. Kontrola przykładowych nakładek P1/P2 dla P5 r001-c18, klatka 335, i r007-c17, klatka 1521, potwierdziła zamierzoną osobę ćwiczącą i oznaczenia klatek; jest to kontrola wizualna, nie ilościowa ocena dokładności.

## Jawna diagnostyka niemetryczna

Diagnostyka P2 definiuje jednostkę długości jako medianę obustronnej długości uda ze stałego okna kalibracyjnego osoby. Model ogólny jest skalowany jednorodnie tak, aby mediana długości uda w pozycji neutralnej wynosiła jedną jednostkę liczbową. Zachowuje to natywne proporcje, translacje stawów, zakresy i sprzężenia. Diagnostyka używa stałego progu reszt 0,25 jednostki uda kalibracyjnego, jako wartości eksperymentalnej, nie standardu fizycznego ani klinicznego.

OpenSim wewnętrznie oznacza swoją liczbową konwencję długości jako metry; diagnostyka celowo interpretuje te współrzędne liczbowe jako znormalizowane jednostki modelu. Publiczna diagnostyka, efekty sprzężone i komunikaty używają `normalized_units` lub `calibration_thigh_unit_not_meter`. Nie deklarują metrów uczestnika. Natywne zrekonstruowane pozycje są przekształcane odwrotnie przez stałą orientację powtórzenia i normalizację osoby do pierwotnego układu MotionBERT, zachowując `model_normalized`, `motionbert_native`, `angular_diagnostic_only` i dokładne pochodzenie obserwacji/modelu. Podstawowa kontrola wejścia IK wyłącznie w metrach pozostaje niezmieniona.

B2 waliduje te same identyfikatory propozycji B1 i ranking osobno w każdej ścieżce/modelu. Numeryczna zmiana podczas składania modelu, niejednoznaczna realizacja, cel nieuzyskany w ograniczonym przeszukiwaniu i brak przesłanek fazy są odrębnymi wynikami. Żadna tolerancja nie jest rozluźniana dla zwiększenia liczby akceptacji. Kontakt z podłożem, równowaga, dynamika, połączone korekty i oceny eksperckie pozostają niesprawdzone.

Residua P1 używają niezweryfikowanej natywnej skali metrowej estymatora. Residua diagnostyczne P2 używają jednostek uda kalibracyjnego, więc ich wartości RMS i progi akceptacji nie są bezpośrednio porównywalne z P1 jako błędy pomiaru. Większe pokrycie rekonstrukcji nie dowodzi większej dokładności pozy ani jakości wskazówek.

## Zaobserwowane wyniki

Wszystkie 670 komórek podstawowych ma wynik: **354 ukończone, 24 błędy i 292 niedostępne**. Grupa niedostępna obejmuje 268 komórek metrycznego P2 oraz 24 komórki P1-B2, dla których porównanie B1 zakończyło się błędem. Wszystkie **268 komórek diagnostyki znormalizowanej ukończono**. Obie ścieżki B0 ukończyły wszystkie 67 widoków.

| Ścieżka modelu | Ukończone widoki B1/B2, DEV | Ukończone widoki B1/B2, odłożone | DEV B2 przyjęte / proponowane | Odłożone B2 przyjęte / proponowane |
| --- | ---: | ---: | ---: | ---: |
| P1-K1 | po 31/33 | po 24/34 | 40/40 | 32/32 |
| P1-K2 | po 31/33 | po 24/34 | 38/38 | 32/32 |
| P2-K1 znormalizowany | po 33/33 | po 34/34 | 51/55 | 54/54 |
| P2-K2 znormalizowany | po 33/33 | po 34/34 | 51/55 | 54/54 |

Błędy podstawowego P1-B1 dotyczą dwóch widoków DEV i dziesięciu odłożonych widoków Camera18, wszystkich poniżej zamrożonego progu pokrycia wejścia. Ich wyniki B2 pozostają niedostępne, nie są odrzuconymi propozycjami. Znormalizowane B2 w DEV filtruje po cztery propozycje na model, ponieważ składanie modelu zmienia inną niezależną współrzędną ponad istniejącą tolerancję numeryczną. K1 zapisuje 16 takich błędów klatek, K2 20 w pięcioklatkowych propozycjach. To niezwalidowane realizacje numeryczne, nie dowód niemożliwości anatomicznej. Żadna proponowana korekta w tym eksperymencie nie została wykazana jako anatomicznie niewykonalna.

| Rekonstrukcja wejścia | DEV przyjęte / klatki | Odłożone przyjęte / klatki | DEV RMS punktów | Odłożone RMS punktów | Jednostka długości |
| --- | ---: | ---: | ---: | ---: | --- |
| P1-K1 | 2665/2901 | 2316/3250 | 0.033419 | 0.033291 | Niezweryfikowane natywne m |
| P1-K2 | 2665/2901 | 2316/3250 | 0.033306 | 0.033145 | Niezweryfikowane natywne m |
| P2-K1 znormalizowany | 2901/2901 | 3250/3250 | 0.104615 | 0.116252 | Udo kalibracyjne |
| P2-K2 znormalizowany | 2901/2901 | 3250/3250 | 0.104395 | 0.114894 | Udo kalibracyjne |

RMS łączy skończone odległości środków stawów, nie błędy względem motion capture. Wszystkie obliczone klatki rekonstrukcji przechodzą zapisane sprawdzenia zakresów, blokad i sprzężeń; klatki nieobliczone nie liczą się jako zaliczone. Cztery unikalne widoki wzorcowe P4 dają osobne 284/284 przyjęte klatki na ścieżkę/model, używane ponownie w obu częściach danych. Ich RMS wynosi 0.032818/0.032626 natywnych m dla K1/K2 w P1 oraz 0.098823/0.098677 jednostek uda kalibracyjnego w znormalizowanym P2. Dwóch uczestników dostarcza 38 odrębnych ocenianych wykonań reprezentowanych przez 67 widoków.

B2 sprawdzające zakresy nie wykazało tu selektywności anatomicznej. Hipoteza do kolejnego eksperymentu mówi, że wzorzec B1 pochodzi już z tej samej rodziny modeli z ograniczeniami, co ogranicza dodatkową selektywność samych zakresów stawów. Nie jest to wynik ogólny. Kontakt, sprzężone przemieszczenia punktów, łączne korekty i niezależnie oceniona jakość wskazówek pozostają osobnymi pytaniami.

## Wykonanie i artefakty

Pierwszy przebieg z częściowo zapełnionym cache trwał 2878.79 s. Weryfikacja publicznym CLI trwała 18.22 s i zachowała dokładnie wyniki wszystkich 67 przypadków. Są to zaobserwowane czasy wykonania i weryfikacji, nie kontrolowany benchmark cache: agregację i prezentację indeksu uzupełniono podczas pierwszego przebiegu przy niezmienionym protokole numerycznym. [Podsumowanie pierwszego przebiegu](../../data/poc/runs/s2-26/first-run-summary.json) zachowuje oryginalne wykonanie.

Przeszły wszystkie 272 testy na hoście. [Niezależny audyt artefaktów](../../data/poc/runs/s2-26/independent-audit.json) potwierdził 1244 sprawdzenia przez ponowne obliczenie cech, 976 sprawdzeń modelu osoby dla konkretnej roli, 244 dokładne porównania zestawów propozycji B1/B2 i 62 porównania historycznych dowodów propozycji DEV. Są to operacje weryfikacji, nie liczby unikalnych plików. Oba indeksy obejrzano przy 1800×1400; [QA indeksu](../../data/poc/runs/s2-26/index-qa.json) sprawdziło wszystkie 691 lokalnych odnośników na język. Te sprawdzenia potwierdzają śledzenie dowodów i spójność wykonania, nie jakość ruchu ani wskazówek.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-26 run-matrix
```

Runner zamraża protokół przed inferencją, wykorzystuje zweryfikowane obserwacje rozwojowe i zapisane dopasowania oraz zapisuje niezależne błędy przypadków/wariantów. P2 bezpośrednio zarządza podprocesem GPU z limitem czasu; nie jest obejmowany drugim limitem, który mógłby osierocić proces potomny. Natywne procesy przypadków mają limit 600 sekund. Minimalne 10 GiB wolnego miejsca blokuje dalsze duże zapisy. Ukończenie oznacza wytworzenie dowodów, nie pełne pokrycie dopasowania ani poprawność ruchu.

Dwujęzyczne `index.en.html` / `index.pl.html` w `data/poc/runs/s2-26/` łączą każdą ukończoną komórkę z komunikatem, a każdy przypadek z pełnym wynikiem. `protocol.json`, `calibration.json`, `poses/`, `cases/`, `summary.json` i zachowane podsumowanie pierwszego przebiegu zapewniają ścieżkę dowodową. Weryfikacja sprawdza skróty artefaktów i odtwarza wyrównania, propozycje i dwujęzyczne komunikaty. Pokrycie dopasowania, jednostki reszt i wykonane kontrole ograniczeń są raportowane osobno według części danych, ścieżki, modelu i roli. Zmienione zapisane dowody są zachowywane osobno przed odnotowaniem błędu integralności.

Lokalne punkty wejścia: [polski indeks](../../data/poc/runs/s2-26/index.pl.html), [podsumowanie](../../data/poc/runs/s2-26/summary.json), [zamrożony protokół](../../data/poc/runs/s2-26/protocol.json), [próby kalibracji](../../data/poc/runs/s2-26/calibration.json). JSON wyrównania macierzy pomija wcześniejszą otoczkę E2 `controlled_comparison`, dlatego skróty wyrównania i wyprowadzone identyfikatory propozycji różnią się między eksperymentami. Porównania historyczne zachowują dokładne skróty cech, pomiary, przedziały próbkowania, fazę i ranking; B1/B2 wewnątrz macierzy współdzielą dokładnie ten sam zestaw propozycji.

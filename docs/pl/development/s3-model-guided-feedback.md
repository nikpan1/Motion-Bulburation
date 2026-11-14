# S3. Wyrównanie czasowe i wyznaczanie korekt z pomocą modelu

[English](../../en/development/s3-model-guided-feedback.md)

| Pole | Wartość |
| --- | --- |
| Status | Implementacja i weryfikacja lokalna ukończone |
| Cel | Wyrównywać wykonania przez DTW, interpretować ruch za pomocą istniejącego modelu biomechanicznego oraz wykorzystywać tę interpretację do wyznaczania i wyjaśniania korekt. |
| Punkt wyjścia | [S2](s2-poc.md), [wyniki macierzy](../variant-matrix.md), [interaktywny podgląd](../interactive-viewer.md) i doprecyzowanie przez autora roli modelu. |
| Pierwszy zakres | Istniejące nagrania przysiadów, wybrane powtórzenia i wzorce; najpierw P1/K1, następnie zgodność P2 i K2. |
| Rezultaty | Komponenty do ponownego użycia, osobny protokół i katalog przebiegów S3, porównania z identyfikowalnym pochodzeniem wyników, rozbudowany podgląd i dokumentacja w obu językach. |

## Decyzja architektoniczna

Model ma wspierać **wyznaczanie korekt**, a nie tylko rekonstruować obserwacje i filtrować propozycje wcześniej utworzone regułą kąta kolana. To uzgodniony kierunek. Poniższa metoda numeryczna jest propozycją implementacyjną, a nie wykazaną poprawą jakości wskazówek.

| Odpowiedzialność | Istniejąca ścieżka S2 | Proponowana ścieżka S3 |
| --- | --- | --- |
| Dopasowanie czasowe | Wyrównanie liniowe po obliczeniu cech; DTW istnieje jako alternatywa diagnostyczna. | Ograniczone DTW na cechach z obserwacji, przed interpretacją porównawczą i wyznaczaniem korekt. |
| Reprezentacja biomechaniczna | Rekonstrukcja, po której wykorzystujemy głównie wspólne geometryczne cechy kolan. | Jawne parametry stawów i segmentów oraz zależności modelu, z oceną podstaw do ich wykorzystania. |
| Wyznaczanie korekty | Ponad 10 stopni różnicy zgięcia kolana w pięciu klatkach najgłębszej fazy. | Różnice wiarygodnych parametrów określają cele; oceny kinematyki prostej pomagają wybrać ograniczone zmiany parametrów. |
| Wyjaśnienie | Różnica liczbowa i wynik kontroli wstawione do szablonu. | Obserwacje, interpretowane parametry, kryteria wyboru, sprawdzone alternatywy i przewidywane efekty uzasadniają każde stwierdzenie. |

Logiczny przepływ danych:

```mermaid
flowchart TD
    V["Dwa nagrania i wybrane powtórzenia"] --> P["Osobna estymacja pozy"]
    P --> F["Cechy do dopasowania obliczone z obserwacji"]
    F --> A["DTW i sprawdzenie jakości dopasowania"]
    A --> I["Interpretacja biomechaniczna w oryginalnym czasie"]
    P --> I
    K["Istniejące modele OpenSim dopasowane do osób"] --> I
    I --> D["Porównanie wiarygodnych parametrów w dopasowanych momentach"]
    A --> D
    D --> C["Wyznaczanie i ocena zmian parametrów modelu"]
    K --> C
    C --> Q["Ograniczenia, spójność czasowa i priorytety"]
    Q --> E["Wyjaśnienia powiązane z dowodami i interaktywny podgląd"]
```

DTW tworzy powiązania czasowe, a nie zastępczą trajektorię ruchu. Zachowujemy oryginalny czas, obserwacje punktów i kalibrację każdej osoby. IK nadal dopasowuje każde nagranie niezależnie w jego oryginalnych klatkach; mapowanie DTW stosujemy przy porównywaniu wynikowych rekordów interpretacji. Istniejące dopasowania można wykorzystać ponownie, jeśli zgadza się komplet informacji o ich pochodzeniu. Ani nagranie wzorcowe, ani DTW nie mogą zmieniać anatomii lub kalibracji modelu osoby wykonującej próbę.

## Początkowe zasady implementacji

1. **Zachowaj S2.** Nie zmieniaj zamrożonych protokołów, wyników, poleceń ani znaczenia B0/B1/B2. Nową konfigurację zapisuj w `configs/s3/`, a wyniki w `data/poc/runs/s3/`. S3 wybiera osobne polecenie lub konfiguracja; nie zmieniaj po cichu `run-matrix` w inny eksperyment.
2. **Najpierw dopasowanie.** Zacznij od istniejących cech kolan na siatce 101 próbek i ograniczonego DTW. Wyrównanie liniowe pozostaje punktem odniesienia. Błąd DTW lub niejednoznaczne dopasowanie oznacza jawnie niedostępne porównanie; nie przechodź automatycznie na wyrównanie liniowe. Zbadaj promienie 5/10/15 na przypadkach syntetycznych i rozwojowych. Wybieraj na podstawie znanego dopasowania czasu i stabilności, a nie wyłącznie mniejszej różnicy kątów po wyrównaniu. Zachowaj różnice amplitudy i oryginalne czasy; nie normalizuj niezależnie zakresu kątów każdego wykonania.
3. **Interpretacja to więcej niż zmiana nazw punktów.** Dla każdego parametru określ znaczenie fizyczne, jednostki, mapowanie współrzędnych modelu, zależności i warunki użycia. Zacznij od obu kolan, a następnie zbadaj zgięcie bioder i względne relacje uda z tułowiem. Nachylenie względem grawitacji, kontakt z podłożem, fizyczna wysokość miednicy i nieobserwowalne rotacje pozostają niedostępne, dopóki nie ustalono ich podstaw. Dopasowana lub zablokowana współrzędna nie jest automatycznie obserwowanym parametrem ruchu.
4. **Wyznaczaj propozycje przez model.** Początkowo zastosuj deterministyczne przeszukiwanie ograniczonego zakresu. Dla kwalifikującego się przedziału odchylenia oceniaj zmiany jednej współrzędnej i zadeklarowanych par współrzędnych z małego, wiarygodnego zestawu; efekty obliczaj kinematyką prostą. Wybieraj parametry na podstawie interpretacji i odchyleń, zamiast najpierw tworzyć starą propozycję dla kolana i dopisywać kontrolę modelu. OpenSim dostarcza model i jego oceny, a nowy komponent przeszukiwania odpowiada za wybór.
5. **Jawnie określ funkcję celu.** Minimalizuj zapisaną, bezwymiarową kombinację różnicy względem wzorca, znormalizowanej wielkości zmiany, nierówności przebiegu w czasie i pogorszenia wcześniej akceptowalnych monitorowanych parametrów. Każdy składnik ma zadeklarowaną skalę; nie dodawaj bezpośrednio stopni i metrów. Zamroź wagi, granice, tolerancje szumu, limity ocen i zasady rozstrzygania remisów przed oceną eksperymentu. Zakresy stawów, blokady i więzy modelu są twardymi kontrolami. Uwzględnij wariant bez zmiany; poprawa musi przekraczać zadeklarowany margines numeryczny lub szumu. Zapisuj składniki przed i po oraz powód wyboru lub wstrzymania propozycji.
6. **Ogranicz wniosek do dowodów.** Cele opisują zbliżenie do tego wzorca według kryteriów eksperymentalnych. Mniejsza wartość funkcji celu nie dowodzi lepszego ćwiczenia. Efekty kinematyki prostej opisują konsekwencje w modelu, a nie przyczynę zaobserwowanego odchylenia ani bezpieczeństwo kliniczne. Propozycje oceniaj osobno; nie przedstawiaj kilku niezależnie zaakceptowanych zmian jako jednej wspólnie zwalidowanej korekty.

Parametry służące wyłącznie do dopasowania mają osobny kontrakt od parametrów wykorzystywanych we wskazówkach. Pierwsza implementacja może współdzielić sygnały kolan, ale benchmark musi ujawniać przypadki, w których DTW maskuje rzeczywistą różnicę amplitudy lub dopasowuje nieobecną fazę. Progi numeryczne i zakresy analizy wrażliwości zostaną ustalone i zapisane w S3.1, S3.5, S3.9 oraz S3.12; dokument nie ustanawia zwalidowanych progów anatomicznych ani klinicznych.

## Kontrakty danych i wykorzystanie istniejącego kodu

Każdy nowy rekord zawiera schemat i rewizję, sumy kontrolne źródeł, identyfikatory przypadku/osoby/modelu/ścieżki, mapowanie oryginalnych klatek i czasu, jednostki, dostępność, powody jakościowe i identyfikator protokołu. Braki i nieobsługiwane wartości są jawne. Oddziel pewność estymatora, residua IK, stabilność parametrów i jakość dopasowania; nie są wymiennymi prawdopodobieństwami.

| Rekord | Wymagana zawartość | Kod do wykorzystania lub adaptacji |
| --- | --- | --- |
| Dopasowanie | Tożsamość cech z obserwacji, metoda, pełna ścieżka, oryginalne klatki i wagi interpolacji, diagnostyka jakości i powód błędu. | `alignment.py`, `dtw.py`; dodaj `correspondence.py`, aby stosować ścieżkę do innej obsługiwanej reprezentacji bez fałszowania sum kontrolnych źródeł. |
| Interpretacja | Współrzędne natywne, przebiegi parametrów o określonym znaczeniu, relacje segmentów, maski podstaw do użycia, stan ograniczeń, residua i tożsamość modelu osoby. | `movement.py`, `opensim_model.py`, `opensim_ik.py`, `normalized_ik.py`; nowe `interpretation.py` i `parameter_registry.py`. |
| Odchylenie | Parametr mający podstawy do oceny, przedział, sparowane wartości źródłowe, kryterium wzorca, wielkość, czas trwania i powody oceny wiarygodności. | Nowe `deviations.py`; `corrections.py` pozostaje wariantem odniesienia S2. |
| Propozycja i ocena | Zmiany parametrów, objęte oryginalne klatki, przewidywane punkty i parametry, składniki celu, ograniczenia, alternatywy, pozycja i decyzja. | Nowe `model_proposals.py`; adaptuj odtwarzanie modelu i kontrole z `validation.py` bez zmiany zamrożonych zasad S2. |
| Wyjaśnienie | Powiązania stwierdzeń z dowodami dla obserwacji, interpretacji, zmiany, przewidywanego efektu, powodu wyboru i ograniczeń. | Nowe `explanation.py`; wykorzystaj wzorce deterministycznego generowania obu języków z `feedback.py`. |
| Przebieg i podgląd | Protokół, wyniki wszystkich przypadków, niezmienne odwołania do artefaktów i rzeczywista kolejność etapów. | Nowe `s3_pipeline.py`; wersjonowane adaptery w `viewer.py` i `viewer_assets/`. |

Ścieżki określają proponowane granice komponentów, nie istniejące implementacje. Wykorzystuj sprawdzoną funkcjonalność; nie kopiuj walidatorów S2, aby po cichu osłabić ich kontrole. Porównanie parametrów natywnych między osobami wymaga tej samej rodziny modelu i konwencji znaczeniowych. Między K1/K2 porównuj jawnie zmapowane wielkości o tym samym znaczeniu, a nie indeksy tablic współrzędnych.

## Instrukcja dla AI implementującego etap

Implementacja rozpoczęła się 14 listopada 2026 na autonomiczne zlecenie autora. AI-DLC odrzucił zasugerowaną przez siebie komendę wyboru planu i nie uruchomił przebiegu. Prace wykonano według specyfikacji i zapisano w osobnym commicie dla każdego zadania, z wyraźną zgodą na równoległą implementację.

Pracuj na wersji angielskiej, synchronizuj polską, zachowuj cudze zmiany i wyłącz `papers/` ze wszystkich odczytów i kontroli. Po autoryzowaniu implementacji wykonuj osobny commit dla ukończonego zadania. W dowodach zapisuj zmienione ścieżki, polecenia, wyniki i odnośniki do artefaktów, a następnie aktualizuj oba statusy. Testy mają sprawdzać znaczenie numeryczne, pochodzenie i zachowanie przy błędach. Implementacja etapu nie wymaga nowych nagrań autora, dostępności ekspertów, usługi LLM ani trenowania nowych modeli.

Poniżej zapisano stan i dowody weryfikacji każdego zadania. Zależności dotyczą tego etapu, chyba że wskazano identyfikator S2. W zamrożonej ocenie zachowano wyniki negatywne i niedostępne.

## Atomowe zadania implementacyjne

### S3.1. Oddziel protokół S3 od punktu odniesienia S2

- **Status** Implemented. **Zależności** Artefakty S2.26, z uwzględnieniem częściowej akceptacji.
- **Zadanie** Dodaj wersjonowany schemat protokołu S3 obejmujący dopasowanie, parametry, jakość, kryteria, przeszukiwanie i ocenę; zachowaj oryginalne sumy kontrolne protokołu S2.
- **Wynik** Schemat i ustawienia w `configs/s3/`, inwentarz artefaktów odniesienia i rejestr decyzji; rozróżnienie ustawień roboczych i późniejszego zamrożonego protokołu oceny.
- **Sprawdzenie** Zmiany S3 nie mogą modyfikować wyników S2 ani używać niezgodnego cache; niekompletne zasady numeryczne blokują zamrożony przebieg oceny.
- **Dowód wykonania** Dodano roboczy protokół, rejestr decyzji i inwentarz S2.26 w `configs/s3/`. Test `python -m pytest tests/test_s3_protocol.py` przeszedł, a `verify_baseline` potwierdził status Partial i wszystkie trzy sumy kontrolne.

### S3.2. Zdefiniuj zapisywalne rekordy etapów

- **Status** Implemented. **Zależności** S3.1.
- **Zadanie** Zaimplementuj powyższe kontrakty z tożsamością źródeł, dostępnością i stanami błędów.
- **Wynik** Schematy i walidatory rekordów oraz małe poprawne i niepoprawne dane testowe.
- **Sprawdzenie** Zapis i odczyt zachowują znaczenie; niezgodne osoby, jednostki, źródła i numery klatek powodują jawny błąd.
- **Dowód wykonania** Dodano wersjonowane rekordy JSON z kontrolą źródeł, jednostek i oryginalnego czasu w `s3_records.py`. Przeszło pięć testów w `tests/test_s3_records.py`.

### S3.3. Oblicz cechy dopasowania z obserwacji

- **Status** Implemented. **Zależności** S3.2, S2.9.
- **Zadanie** Udostępnij istniejące cechy kolan z obserwacji niezależnie od IK i parametrów wskazówek.
- **Wynik** Artefakty cech dopasowania z powiązaniem do źródła i kluczami cache.
- **Sprawdzenie** Obliczenie nie wymaga dopasowanego modelu; zmiana modelu ciała nie zmienia tych cech; różnice amplitudy i braki obserwacji pozostają zachowane.
- **Dowód wykonania** Dodano ekstrakcję cech kolan wyłącznie z obserwacji i cache oparty na zawartości w `s3_alignment.py`. Test `tests/test_s3_alignment.py` potwierdził zachowanie amplitudy i braków oraz niezależność od modelu.

### S3.4. Dodaj diagnostykę jakości ścieżki DTW

- **Status** Implemented. **Zależności** S3.3, S2.11.
- **Zadanie** Rozszerz adapter ograniczonego DTW o wykorzystanie granicy pasma, ciągi powtarzanych dopasowań, lokalne rozciągnięcia i jawne wyniki kontroli jakości.
- **Wynik** Rekordy dopasowania S3 z pełną ścieżką, wartościami diagnostycznymi, aktywnymi limitami i powodami decyzji.
- **Sprawdzenie** Końce i monotoniczność pozostają zachowane; nadmierne rozciągnięcie, braki obserwacji i brak dopuszczalnej ścieżki są rozróżniane; niepoprawna ścieżka nie trafia do porównania.
- **Dowód wykonania** Zapisano ścieżki w czasie źródłowym, diagnostykę pasma i rozciągnięcia, progi i kategorie błędów w `s3_alignment.py`. Testy S3 i bazowego DTW przeszły.

### S3.5. Niezależnie sprawdź dopasowanie czasu

- **Status** Implemented. **Zależności** S3.4.
- **Zadanie** Zbuduj testy o znanym przekształceniu czasu: jednolita szybkość, różne tempo zejścia i wstawania, pauzy, brakujące fazy, zmiana samej amplitudy i luki obserwacji; porównaj metodę liniową i DTW.
- **Wynik** Błąd mapowania czasu, odrzucone przypadki i analiza wrażliwości; zapisany wybór ustawień DTW na podstawie danych syntetycznych i rozwojowych P4.
- **Sprawdzenie** Odzyskanie czasu oceniane jest względem znanego mapowania z tolerancją zadeklarowaną przed benchmarkiem; pauzy z niejednoznacznym dopasowaniem są oznaczane, a mniejsza różnica kątów nie wystarcza do zaliczenia.
- **Dowód wykonania** Polecenie `python -m motion_bulbulation.s3_benchmark` wybrało promień 10. Spełniono uprzednio ustalony próg p95 równy 3 próbkom, wstrzymano pauzę, brak wstawania i lukę, a wybrany DTW dopuścił 1 z 33 przypadków P4. Zobacz [wyniki JSON](../../../data/poc/runs/s3/alignment-benchmark.json).

### S3.6. Uruchom dopasowanie przed przetwarzaniem porównawczym

- **Status** Implemented. **Zależności** S3.5.
- **Zadanie** Wprowadź punkt uruchomienia S3 do granicy dopasowania i zapisuj jego powodzenie lub błąd przed dalszą interpretacją.
- **Wynik** Początkowy runner etapów `s3_pipeline.py` z możliwością wznowienia od zapisanego dopasowania.
- **Sprawdzenie** Nieudane dopasowanie blokuje wyznaczanie korekt, zachowując wcześniejsze dowody do inspekcji; nie ma ukrytego przejścia na metodę liniową ani zmiany oryginalnego czasu.
- **Dowód wykonania** Polecenie `python -m motion_bulbulation.s3_pipeline` zapisało i ponownie odczytało dopasowanie. Trzy przypadki zwróciły kolejno ok, unavailable i failed, bez zastępowania metody. Zobacz [podsumowanie](../../../data/poc/runs/s3/alignment-smoke/summary.json).

### S3.7. Zdefiniuj rejestr parametrów biomechanicznych

- **Status** Implemented. **Zależności** S3.2, S2.12.
- **Zadanie** Opisz parametry kolan i kandydatów dla bioder lub segmentów: znak, jednostki, mapowanie natywne, układ odniesienia, zależności, wymagania obserwacji i dopuszczalne grupy zmian.
- **Wynik** `parameter_registry.py` i dwujęzyczny słownik odróżniający wartości mierzone, wnioskowane, zablokowane i nieobsługiwane.
- **Sprawdzenie** Znane konfiguracje kinematyki prostej odtwarzają definicje; zablokowana kostka lub niezweryfikowana grawitacja nie mogą być przedstawiane jako obserwowany stopień swobody.
- **Dowód wykonania** Dodano dwujęzyczne definicje, jednostki, warunki wiarygodności i mapowanie współrzędnych w `parameter_registry.py`. Próby modeli K1 i K2 potwierdziły kąty natywne i kąty wyznaczone z punktów modelu.

### S3.8. Eksportuj interpretację ruchu z IK

- **Status** Implemented. **Zależności** S3.6, S3.7, S2.13.
- **Zadanie** Dostosuj istniejące dopasowanie każdej osoby do nowego rekordu interpretacji w oryginalnym czasie.
- **Wynik** `interpretation.py`, przebiegi parametrów próby i wzorca, diagnostyka dopasowania i pochodzenie.
- **Sprawdzenie** Odtworzenie modelu daje zapisane punkty w zadeklarowanej tolerancji; cache wymaga zgodnej tożsamości; wzorzec nie zmienia kalibracji osoby wykonującej próbę.
- **Dowód wykonania** `interpretation.py` sprawdza opis cache i tożsamość modelu, a następnie odtwarza współrzędne w oryginalnych klatkach. Maksymalny błąd odtworzenia pary wyniósł 1,29e-9 m modelu dla P1 i 5,31e-6 jednostki długości uda kalibracyjnego dla P2.

### S3.9. Dopuszczaj parametry według stabilności i podstaw obserwacji

- **Status** Implemented. **Zależności** S3.8.
- **Zadanie** Zmierz wrażliwość na zadeklarowane zaburzenia obserwacji i dozwolone inicjalizacje dopasowania; połącz te dowody z widocznością, residuami i blokadami modelu.
- **Wynik** Maski dopuszczenia parametrów, diagnostyka stabilności i wcześniej zadeklarowane progi akceptacji osobno dla każdej ścieżki i modelu.
- **Sprawdzenie** Małe residuum punktów nie uzasadnia użycia niestabilnego parametru; niepewne wartości bioder, tułowia lub rotacji są wstrzymywane z powodem, a nie podawane jako fakt.
- **Dowód wykonania** Trzy próby stabilności dla każdego dopasowania potwierdziły obie strony na 151 oryginalnych klatkach każdej z czterech ścieżek przypadku PM_038-r002-c17 i jego odniesienia. Największa zmiana wyniosła 2,32 stopnia dla P1 i 3,35 stopnia dla P2. Zobacz [wyniki stabilności](../../../data/poc/s3-interpretation-evidence.json).

### S3.10. Zastosuj jedno dopasowanie do parametrów interpretacji

- **Status** Implemented. **Zależności** S3.9.
- **Zadanie** Przenieś ścieżkę DTW z obserwacji na oryginalne rekordy interpretacji próby i wzorca, zachowując pełne dopasowania i jawną zasadę interpolacji lub agregacji.
- **Wynik** `correspondence.py` i sparowane rekordy parametrów z sumami kontrolnymi źródeł dopasowania oraz interpretacji.
- **Sprawdzenie** Różne długości i dopasowania wiele-do-jednego prowadzą do zapisanych oryginalnych klatek; luki pozostają niepoprawne; zmiana B0/B1 lub generatora nie może po cichu przeliczać wspólnej ścieżki.
- **Dowód wykonania** `correspondence.py` zachowuje wszystkie pary siatki, stosuje medianę w oryginalnym czasie zapytania i wymaga wiarygodnych klatek odniesienia. Test potwierdził różne czasy trwania, powiązania źródeł i niedostępne przedziały.

### S3.11. Wykryj przedziały odchyleń mających podstawy do oceny

- **Status** Implemented. **Zależności** S3.10.
- **Zadanie** Wykrywaj ciągłe różnice parametrów przekraczające ustawione tolerancje lub poziom szumu w dopasowanym ruchu, zachowując czas trwania i kontekst oryginalnej fazy.
- **Wynik** `deviations.py` z granicami przedziałów i dowodami, także podczas schodzenia lub wstawania, jeśli dane to umożliwiają.
- **Sprawdzenie** Kontrolowane odchylenie poza pięcioma klatkami najgłębszej fazy zostaje wykryte; szum, niepewne przedziały i luki nie tworzą pewnych rozpoznań.
- **Dowód wykonania** `deviations.py` wykrywa ciągłe rozbieżności ze znakiem w oryginalnych klatkach. Test wykrył odchylenie podczas zejścia i wstrzymał krótkie lub niewiarygodne przedziały.

### S3.12. Określ cele korekty i składniki funkcji celu

- **Status** Implemented. **Zależności** S3.11.
- **Zadanie** Zamień kwalifikujące się przedziały w cele względem wzorca i zamrożoną funkcję o znormalizowanych jednostkach, z wariantem bez zmiany, regularyzacją i skutkami ubocznymi.
- **Wynik** Rekordy kryteriów i czyste funkcje oceny celu; jawne wagi, skale, granice propozycji, margines poprawy i budżet przeszukiwania w konfiguracji S3.
- **Sprawdzenie** Identyczny ruch preferuje brak zmiany; przeliczenie stopni i radianów zachowuje ranking; nieobsługiwane parametry i nieskalibrowane długości fizyczne nie wchodzą do celu.
- **Dowód wykonania** `criterion.py` oblicza bezwymiarowe składniki celu, zmiany, gładkości i skutków ubocznych ze skalami i marginesem. Testy potwierdziły niezależność od jednostki, odrzucanie niewiarygodnych danych i brak zmiany.

### S3.13. Oceniaj hipotetyczne zmiany modelu

- **Status** Implemented. **Zależności** S3.12.
- **Zadanie** Zaimplementuj czystą ocenę ograniczonej zmiany dopuszczonych współrzędnych niezależnych, z uwzględnieniem zadeklarowanych więzów przez kinematykę prostą.
- **Wynik** Współrzędne natywne, punkty, parametry interpretacji, składniki celu i kontrole przed i po dla każdej ocenianej klatki.
- **Sprawdzenie** Zerowa zmiana odtwarza stan bazowy; znane zmiany dają oczekiwane efekty; naruszenia blokad lub zakresów i niezamierzone zmiany innych współrzędnych niezależnych są jawnymi błędami.
- **Dowód wykonania** Ewaluacja natywna w `model_proposals.py` odtworzyła konfiguracje K1, zachowała niezależne współrzędne i wykryła ograniczenia zakresu, blokady oraz skutki sprzężeń.

### S3.14. Wyznaczaj propozycje na podstawie ocen modelu

- **Status** Implemented. **Zależności** S3.13.
- **Zadanie** Zaimplementuj deterministyczne przeszukiwanie ograniczonego zakresu dopuszczonych pojedynczych współrzędnych i zadeklarowanych par, zachowując alternatywy i ich efekty.
- **Wynik** `model_proposals.py` z wyborem, brakiem zmiany lub wstrzymaniem, liczbą ocen, stanem zbieżności i zasadami remisów.
- **Sprawdzenie** Syntetyczne przykłady zależnych parametrów pokazują wpływ relacji modelu na wybór; zmiana relacji może zmienić wybraną propozycję; przekroczenie budżetu nie jest oznaczane jako zbieżność lub akceptacja.
- **Dowód wykonania** Deterministyczne przeszukiwanie zachowało wszystkie 43 warianty próby kontrolnej. Zmiana syntetycznego sprzężenia zmieniła wybraną grupę, a wyczerpanie budżetu wstrzymało wskazówkę.

### S3.15. Sprawdź ciągłość korekty w jej przedziale

- **Status** Implemented. **Zależności** S3.14.
- **Zadanie** Zastosuj proponowany przebieg zmiany w przedziale i zadeklarowanym otoczeniu jego granic; sprawdź każdą oryginalną konfigurację i przejścia brzegowe.
- **Wynik** Zwalidowane efekty w przedziale, diagnostyka ciągłości oraz jawne błędy granic lub pokrycia.
- **Sprawdzenie** Odrzuć skok w jednej klatce i nieciągłość na granicy mimo akceptowalnych pojedynczych pozycji; nie interpoluj luk ani nie sugeruj walidacji całego poprawionego nagrania.
- **Dowód wykonania** Kontrola profilu w `model_proposals.py` sprawdza sąsiednie klatki, zerową zmianę na granicach i szybkość zmian kąta. Testy wykryły skok i brak kontekstu.

### S3.16. Uporządkuj propozycje i oddziel konflikty

- **Status** Implemented. **Zależności** S3.15.
- **Zadanie** Uszereguj propozycje według zamrożonych zasad poprawy celu i podstaw oceny; usuń duplikaty oraz oznacz nakładające się lub niezgodne zmiany.
- **Wynik** Deterministyczny ranking z powodami pozycji, wykluczeniami i grupami alternatyw.
- **Sprawdzenie** Niższa pozycja lub wstrzymanie ma sprawdzalny powód; niezależne propozycje nie są opisywane ani wizualizowane jako wspólnie zwalidowane.
- **Dowód wykonania** Ranking przechowuje duplikaty i nakładające się kandydatury jako oddzielne alternatywy ze źródłem i powodem wykluczenia. Test rankingu przeszedł.

### S3.17. Zbuduj rekordy dowodów wyjaśnienia

- **Status** Implemented. **Zależności** S3.16.
- **Zadanie** Połącz każde stwierdzenie wyjaśnienia z obserwacją, uzasadnioną interpretacją, kryterium celu, wybraną zmianą, ocenionymi skutkami i decyzją rankingu.
- **Wynik** `explanation.py` z maszynowo czytelnymi odwołaniami stwierdzenie/dowód i powodami niepewności.
- **Sprawdzenie** Brak dowodu usuwa związane stwierdzenie; odrzucona alternatywa nie może być opisana jako wybrana; efekty wynikają z obliczeń modelu, nie z udowodnienia przyczyny pierwotnego ruchu.
- **Dowód wykonania** `explanation.py` wiąże stwierdzenia z artefaktami i wskazanymi danymi. Testy potwierdziły wstrzymanie opisu działania przy brakujących lub odrzuconych dowodach.

### S3.18. Wygeneruj zwięzłe wskazówki po polsku i angielsku

- **Status** Implemented. **Zależności** S3.17.
- **Zadanie** Generuj deterministyczne sformułowania kiedy/co/o ile/dlaczego, przewidywane skutki i przyczyny wstrzymania.
- **Wynik** Zgodne teksty PL/EN z tego samego rekordu wyjaśnienia, bez zależności od LLM.
- **Sprawdzenie** Oba języki zachowują stronę, kierunek, przedział, jednostki i decyzję; zmiana dowodu aktualizuje odpowiadające stwierdzenie; testy numeryczne nie są przedstawiane jako opinia eksperta.
- **Dowód wykonania** `python -m pytest tests/test_s3_proposals.py` sprawdził deterministyczne komunikaty po polsku i angielsku, kierunek zmiany, czas i status.

### S3.19. Ukończ lokalne polecenie S3

- **Status** Implemented. **Zależności** S3.18.
- **Zadanie** Połącz etapy interpretacji, odchyleń, propozycji i wskazówek z runnerem S3, z możliwością wznowienia i jawnym wynikiem każdego zleconego przypadku.
- **Wynik** Udokumentowane CLI dla jednego przypadku i wybranej serii, odrębne od polecenia S2.
- **Sprawdzenie** Para rozwojowa P1/K1 przechodzi cały proces; powtórzenie i wznowienie zachowują dowody; zmiana ustawień unieważnia właściwy cache; braki danych mają wyniki dostępne do inspekcji.
- **Dowód wykonania** Polecenie `python -m motion_bulbulation run-s3 --case PM_038-r015-c18 --case PM_038-r002-c17 --method dtw --method linear --output data/poc/runs/s3/local-demo` dało trzy pełne analizy i jedno niedostępne dopasowanie. Ponowne uruchomienie zachowało 55 sum źródeł i wyników, a brakujący przypadek zwrócił zapisany błąd. Zobacz [podsumowanie](../../../data/poc/runs/s3/local-demo/summary.json) oraz zamrożony protokół `configs/s3/evaluation.json`.

### S3.20. Eksportuj S3 do interaktywnego podglądu

- **Status** Implemented. **Zależności** S3.19.
- **Zadanie** Dodaj wersjonowany eksporter S3 i wpis katalogu z dopasowaniem, interpretacją, alternatywami, efektami i dowodami wyjaśnień.
- **Wynik** Schemat podglądu S3 i adapter w `viewer.py`, zachowujące istniejące eksporty S2.
- **Sprawdzenie** Oba schematy współistnieją w jednym katalogu; zmienione artefakty są odrzucane; podgląd nie tworzy nieistniejących wyników pośrednich.
- **Dowód wykonania** Przeglądarka kataloguje S2 i S3 razem oraz sprawdza sumy kontrolne plików S3 przed eksportem. Testy eksportu i naruszenia plików w `tests/test_s3_viewer.py` przeszły.

### S3.21. Pokaż nową architekturę w interfejsie diagnostycznym

- **Status** Implemented. **Zależności** S3.20.
- **Zadanie** Pokaż DTW przed interpretacją biomechaniczną, następnie różnice parametrów, propozycje z modelu i wyjaśnienia; dodaj inspekcję dopasowanych momentów lub ścieżki oraz efektów wybranej alternatywy.
- **Wynik** Rozbudowane `viewer_assets/` z kolejnością etapów właściwą dla przebiegu i bezpośrednim przejściem do dowodów.
- **Sprawdzenie** Odtwarzanie w przeglądarce wykorzystuje zapisaną ścieżkę DTW; wybór propozycji pokazuje rzeczywiste zmiany parametrów i powody; odrzucenia i nieobsługiwane wyniki pozostają widoczne; S2 zachowuje historyczną kolejność etapów.
- **Dowód wykonania** Widok etapów S3 pokazuje zapisane dopasowanie przed interpretacją, umożliwia kontrolę ścieżki, skutków i powodów wstrzymania. Testy Python i Node przeszły, a próbny eksport obejmuje dwa rzeczywiste przypadki.

### S3.22. Niezależnie porównaj dopasowanie i generowanie

- **Status** Implemented. **Zależności** S3.19.
- **Zadanie** Wykonaj opisane poniżej kontrolowane porównanie P1/K1 na danych rozwojowych P4, zamrażając protokół numeryczny przed tą oceną.
- **Wynik** Wyniki tych samych przypadków dla wyrównania liniowego/DTW i starego generatora/generatora z modelem, z brakiem zmiany i błędami.
- **Sprawdzenie** Generatory otrzymują to samo dopasowanie i interpretację dla danej metody wyrównania; oddziel efekty numeryczne i pokrycie od jakości wskazówek; dopasowanie czasu oceniaj błędem względem znanego przekształcenia.
- **Dowód wykonania** `python -m motion_bulbulation.s3_evaluation compare --workers 6` objęło 66 warunków dopasowania dla 33 przypadków P4. [Wyniki JSON](../../../data/poc/runs/s3/evaluation/comparison.json) zapisują oba generatory, powiązania ze źródłami, wyniki według wykonań, koszty i 3764 sprawdzone odsyłacze.

### S3.23. Sprawdź alternatywne estymatory i modele ciała

- **Status** Implemented. **Zależności** S3.22, S2.24, S2.25.
- **Zadanie** Zastosuj zamrożone kontrakty S3 do P1/K2 i P2/K1/K2, jawnie wydzielając diagnostykę znormalizowaną tam, gdzie skala fizyczna pozostaje nierozwiązana.
- **Wynik** Macierz zgodności i podstaw oceny, zmapowane parametry o wspólnym znaczeniu oraz powody błędów poszczególnych ścieżek.
- **Sprawdzenie** Wartość znormalizowana nie jest oznaczana jako metry; znaczenia nie przenosimy indeksem współrzędnej; brak podstawowej kalibracji metrycznej P2 pozostaje niedostępny i nie zamienia się w ukończony wynik S2.
- **Dowód wykonania** [Przebieg 12 warunków zgodności](../../../data/poc/runs/s3/compatibility/compatibility.json) ukończył sześć analiz liniowych i jedną DTW z K2, zapisując pięć wstrzymanych ścieżek DTW. Oba modele P2 zachowały jednostki znormalizowane.

### S3.24. Opublikuj lokalne wnioski i zapis akceptacji

- **Status** Implemented. **Zależności** S3.21, S3.22, S3.23.
- **Zadanie** Podsumuj rzeczywiście wdrożoną architekturę, obsługiwane parametry, kontrolowane porównania, ograniczenia i dalsze pytania badawcze w dokumentacji obu języków.
- **Wynik** Strona wyników S3, powtarzalne polecenia, przykłady podglądu i dowody zadań; bez publikacji zewnętrznej.
- **Sprawdzenie** Każde zlecenie ma wynik, nieobsługiwane możliwości są jawne, a raport oddziela weryfikację implementacji, odzyskiwanie danych syntetycznych, eksploracyjne wyniki nagrań i ewentualną niezależną ocenę człowieka.
- **Dowód wykonania** [Dwujęzyczne wyniki](s3-results.md) opisują dostępne parametry, próby syntetyczne, ewaluację P4, zgodność, polecenia odtworzenia oraz przykłady podglądu. Ocena przez ludzi pozostaje odrębnym zadaniem.

## Kontrolowane porównanie i akceptacja

Zastosuj porównanie dwóch czynników na P1/K1: **wyrównanie liniowe albo DTW**, skrzyżowane ze **starą regułą kolana albo wyznaczaniem korekt z pomocą modelu**. Każde dopasowanie oblicz raz z tych samych cech obserwacyjnych; oba generatory otrzymują tę ścieżkę i tę samą interpretację w oryginalnym czasie. Zachowaj estymację, modele osób, wzorce, kwalifikujące się przypadki, zasady walidacji porównywalnych zmian i format tekstu. Osobno raportuj działania nieobsługiwane przez dany generator; odrzucona propozycja nie jest poprawnym rozpoznaniem braku błędu. Niezmieniony przebieg S2 pozostaje dowodem historycznym, a nie w pełni kontrolowanym porównaniem S3. B0 pozostaje osobno oznaczoną diagnostyką reprezentacji.

Raportuj błąd czasu dla znanych przekształceń, jakość ścieżki, stabilność parametrów, pokrycie wskazówkami, wstrzymania i odrzucenia, przewidywaną poprawę celu i skutki uboczne, zgodność wyjaśnień z dowodami, czas wykonania i wyczerpanie budżetu przeszukiwania. Powtarzane widoki agreguj odpowiednio według wykonania lub osoby. P5 było już oglądane w S2 i nie może być przedstawiane jako nietknięty zbiór testowy S3; ponowne użycie jest eksploracyjne. Nowe niezależne dane i ocena ekspercka są dalszymi potrzebami badawczymi, nie ukrytymi warunkami implementacji. Ocena jasności i trafności przez ekspertów zależy od dostępności oceniających.

Akceptacja techniczna S3 wymaga działającego generatora z identyfikowalnym pochodzeniem wyników, wykazanego wykorzystania zależności modelu w kontrolowanych testach, sprawdzonego dopasowania, zachowania danych oryginalnych, jawnych masek podstaw oceny, wiernych wyjaśnień i odtwarzania rzeczywistych etapów S3. Trzeba przetworzyć prawdziwe nagrania i opisać ich wyniki, nawet gdy propozycje są wstrzymywane. Mniejsza różnica, większa liczba akceptacji i atrakcyjna wizualizacja nie są kryteriami poprawy jakości wskazówek. Ukończony eksperyment z negatywnym wynikiem jest poprawnym dowodem; niezaimplementowany komponent pozostaje nieukończony.

## Granice zakresu i decyzje do rozstrzygnięcia

- **Uzgodnione:** DTW poprzedza interpretację porównawczą; biomechanika wspiera generowanie; zachowujemy istniejące modele, oba języki i dowody S2.
- **Propozycja metody:** deterministyczne przeszukiwanie ograniczonego zakresu z pomocą modelu, mały rejestr uzasadnionych parametrów i szablony oparte na dowodach. S3.9/S3.12/S3.14 muszą przed oceną ustalić parametry, granice i wagi celu mające uzasadnienie.
- **Warunkowe:** interpretacja bioder i tułowia, skala fizyczna, grawitacja i zgodność znaczeń między modelami wymagają dowodów. W razie ich braku oznacz niedostępność.
- **Odłożone:** nowe ćwiczenia, własny model ciała, analiza sił/dynamiki/kontaktu/równowagi, twierdzenia kliniczne, uczone polityki korekt, tekst z LLM, uwzględnianie opisu trenera, animacje diffusion i produkcyjna platforma internetowa.

[Przyszłe rozszerzenia](../future-extensions.md) pozostają osobne. Doprecyzowanie roli nie upoważnia do twierdzenia, że obecny model rozumie ruch, identyfikuje ludzką przyczynę błędu lub wyznacza jedyne poprawne wykonanie.

## Końcowy blok S3: prezentacyjny podgląd modelu 3D

**Cel:** wyraźnie i atrakcyjnie pokazać przejście od obrazu, przez punkty, do interpretacji biomechanicznej. Etap biomechaniczny ma prezentować animowany model ciała z bryłowymi segmentami i widocznymi stawami, z możliwością obrotu, przybliżenia i porównania ze wzorcem. Immersja oznacza tutaj przestrzenny, angażujący podgląd w przeglądarce; gogle VR nie są wymagane.

S3.20–S3.21 zapewniają podgląd diagnostyczny. S3.25–S3.29 obejmują geometrię ciała, scenę przestrzenną i tryb prezentacji. S3.24 dokumentuje część analityczną, a S3.29 akceptację demonstracji.

### Język wizualny kolejnych reprezentacji

| Reprezentacja | Co odbiorca zobaczy | Co ma być od razu czytelne |
| --- | --- | --- |
| Punkty 2D | Film z lekką nakładką punktów i połączeń, wyróżnienie wybranego stawu. | Gdzie estymator znalazł ciało na obrazie. |
| Poza 3D | Przestrzenny szkielet z punktów i cienkich segmentów, obrót kamery, pomocnicze osie lub siatka. | Jak estymator odtworzył przestrzenne położenie punktów. |
| Interpretacja biomechaniczna | Oświetlony model ciała z bryłami segmentów lub gotową geometrią kości, widoczne stawy i łuki wybranych kątów. | Jak punkty zostały opisane przez strukturę i parametry modelu ciała. |
| Różnice | Próba i wzorzec obok siebie lub jako rozróżnialne nałożone sylwetki; wybrany parametr podświetla właściwy segment. | Które ustawienie różni się w dopasowanym momencie i jaka jest jego wartość. |
| Korekta | Oryginalny model i półprzezroczysty model po zmianie, strzałka lub ślad przemieszczenia oraz krótka etykieta efektu. | Co zmienia wybrana propozycja i na jakie części modelu wpływa. |

Stałe kolory identyfikują próbę, wzorzec i korektę w całym interfejsie; etykiety i różne style umożliwiają rozróżnienie także bez koloru. Oświetlenie, cieniowanie i czytelne proporcje segmentów mają dawać wrażenie przestrzeni. Kamera i skala prezentacyjna pozostają porównywalne między reprezentacjami; przekształcenia widoku nie zmieniają danych.

### Gotowa geometria i zgodność z modelem

Pierwszy wybór to geometria powiązana z używanym K1/K2. Lokalne pliki `.osim` odwołują się m.in. do `r_pelvis.vtp`, `l_pelvis.vtp`, `r_femur.vtp` i `r_tibia.vtp`; dotychczasowy solver nie potrzebował tych zewnętrznych siatek. Ich kompletność, dostępność i warunki wykorzystania trzeba sprawdzić podczas implementacji. Nie zakładamy, że wszystkie siatki są już pobrane; [notatka K1](../opensim-model.md) zachowuje ograniczenia dotyczące redystrybucji zasobów.

Jeśli pasująca geometria nie jest dostępna na odpowiednich warunkach, domyślnym wariantem zastępczym będzie estetyczna, uproszczona sylwetka z brył reprezentujących segmenty ciała, sterowana transformacjami istniejącego modelu. To geometria wyświetlania, a nie nowy model biomechaniczny. Obcy gotowy avatar wymaga jawnego mapowania segmentów i sprawdzenia skali, osi oraz ruchu stawów; sam atrakcyjny wygląd nie wystarcza do podłączenia go do danych.

### S3.25. Przygotuj geometrię ciała do prezentacji

- **Status** Implemented. **Zależności** S3.24.
- **Zadanie** Zinwentaryzuj geometrię K1/K2, sprawdź źródła i warunki użycia oraz przygotuj uproszczone siatki do przeglądarki lub bryłową sylwetkę zastępczą z własnych prymitywów.
- **Wynik** Manifest zasobów z pochodzeniem, sumami kontrolnymi, jednostkami, osiami, powiązaniem z segmentami, lokalnymi transformacjami i skalowaniem; podgląd neutralnej sylwetki. Zasoby zewnętrzne pozostają poza Gitem, a eksport zawiera je tylko przy ustalonych warunkach użycia.
- **Sprawdzenie** Wybrany model pokazuje co najmniej miednicę, tułów, uda, podudzia i stopy jako czytelne bryły; wszystkie użyte siatki mają rozstrzygnięte pochodzenie. Brak siatki uruchamia opisany wariant uproszczony, a nie niewidoczny segment.
- **Dowód wykonania** Inwentarz znalazł 81 różnych nazw siatek dla każdego z K1 i K2 i brak lokalnych VTP. Zapisany manifest zawiera autorskie bryły miednicy, tułowia, ud, goleni i stóp.

### S3.26. Eksportuj rzeczywisty ruch segmentów modelu

- **Status** Implemented. **Zależności** S3.25.
- **Zadanie** Odtwarzaj zapisane współrzędne OpenSim i eksportuj transformacje brył oraz ramek stawów dla każdej oryginalnej klatki, także dla zwalidowanych wariantów korekty.
- **Wynik** Wersjonowany rekord sceny: tożsamość modelu i geometrii, transformacje segmentów, lokalne przyłączenia siatek, skala osoby, osie/jednostki, maski dostępności, parametry i mapowanie czasu. Powiązanie z eksportem S3.20.
- **Sprawdzenie** Punkty kontrolne odtworzone z transformacji sceny zgadzają się z natywną kinematyką prostą w zadeklarowanej tolerancji; obejmuje to lewą/prawą stronę, przesunięcia stawu kolanowego i skalowanie. Nie skaluj geometrii osoby podwójnie. Niewyznaczone lub zablokowane części pełnej sylwetki zachowują jawny stan założenia, a P2 zachowuje jednostki znormalizowane.
- **Dowód wykonania** `s3_scene.py` wyeksportował 81 oryginalnych klatek próby i 71 wzorca oraz wybrane przedziały korekt. Testy sprawdziły strony ciała, translację kolan i odtwarzanie z tolerancją 1e-5 jednostki modelu.

### S3.27. Zbuduj przestrzenny renderer biomechaniki

- **Status** Implemented. **Zależności** S3.26.
- **Zadanie** Dodaj lokalny renderer 3D w przeglądarce z animacją segmentów, oświetleniem, obrotem, przesuwaniem i przybliżaniem kamery, widokami przód/bok oraz wyborem stawu lub segmentu. Wersję biblioteki renderującej przypnij przy implementacji.
- **Wynik** Scena bryłowego modelu dla próby i wzorca, zsynchronizowana z filmami i DTW; wybór stawu pokazuje nazwę, wartość parametru i podstawę jego oceny. Pomocnicza siatka opisuje układ prezentacji, nie pomiar kontaktu z podłożem.
- **Sprawdzenie** Dwa modele dają się płynnie odtwarzać i obracać na środowisku lokalnym; cel to co najmniej 30 FPS przez 10 sekund przy widoku 1280×720, z zapisem urządzenia, ustawień, mediany i 95. percentyla czasu klatki. Przy przeciążeniu redukuj szczegółowość geometrii. Przewijanie do klatki pokazuje zapisany stan, a brak WebGL lub geometrii pozostawia działający podgląd diagnostyczny z komunikatem.
- **Dowód wykonania** Lokalny renderer WebGL ma wersję `articulated-solids-1` w `s3_spatial.js` i działa bez biblioteki zewnętrznej. Rysuje oba modele oraz umożliwia obrót, przesunięcie, zoom, wybór stawu, zmianę widoku, regulację szczegółowości i powrót do diagnostyki.

### S3.28. Dodaj tryb prezentacji i czytelne efekty korekt

- **Status** Implemented. **Zależności** S3.27.
- **Zadanie** Dodaj tryb pełnoekranowej prezentacji z przechodzeniem po etapach, dużymi zsynchronizowanymi widokami, przełączaniem próba/wzorzec/nałożenie i przed/po oraz wyróżnianiem wybranego parametru. Zachowaj dostęp do trybu diagnostycznego.
- **Wynik** Wyraźnie odmienne widoki filmu z punktami 2D, szkieletu 3D i bryłowego modelu biomechanicznego; łuki kątów, podświetlone segmenty i zapisane efekty wybranej korekty. Punkt diagnostyczny zachowuje również tryb, kamerę, warstwy i wybrany parametr.
- **Sprawdzenie** Przejście między reprezentacjami zachowuje wybraną chwilę i synchronizację. Model po zmianie pojawia się tylko w objętym oceną przedziale i dla wybranej zaakceptowanej propozycji; odrzucone alternatywy są dostępne jako jawna diagnostyka. Pełna sylwetka odróżnia parametry odtworzone od przyjętych; nie sugeruje pomiaru sił ani aktywacji mięśni. Tryb prezentacji nie uruchamia ponownie inferencji ani nie wymaga zewnętrznych usług.
- **Dowód wykonania** Demonstracja w przeglądarce objęła zmianę etapów, pełny ekran, nałożenie modeli, widoki przed i po oraz przywrócenie klatki, wybranej alternatywy, stawu, warstw i kamery. Zmiany pojawiają się tylko w zapisanych klatkach oceny.

### S3.29. Sprawdź i przygotuj powtarzalną demonstrację

- **Status** Implemented. **Zależności** S3.28.
- **Zadanie** Przygotuj lokalny zestaw pokazowy z istniejących zapisanych wyników oraz sprawdź wygląd, sterowanie, zgodność danych i ponowne otwarcie sesji. Zaktualizuj dokumentację i końcowy zapis akceptacji S3.
- **Wynik** Scenariusz pokazu od filmu do korekty, zapisane punkty demonstracyjne, obrazy porównawcze reprezentacji, krótki zapis animacji oraz wyniki pomiarów płynności. Uwzględnij rzeczywiste dostępne przykłady korekty i braków lub odrzucenia; przypadki syntetyczne oznacz osobno.
- **Sprawdzenie** W przeglądarce sprawdź pełną sekwencję, obrót i wybór stawu, pauzę/przewijanie, dopasowanie czasu, przed/po, pełny ekran oraz przywrócenie zapisanej sesji. Na obrazach tego samego momentu punkty 2D, szkielet 3D i bryłowy model różnią się strukturą wizualną, nie tylko kolorem. Czytelność sprawdź na ekranie laptopa i pełnym ekranie prezentacji; błędy WebGL, brak danych i niedostępne zasoby mają obsłużone stany. Pakiet działa lokalnie bez sieci po przygotowaniu zasobów i zachowuje zgodność odtwarzania S2/S3.
- **Dowód wykonania** [Pomiar w przeglądarce](../../../data/poc/s3-demonstration/playback-measurements.json) obejmuje 10 s w Chrome, 144 wywołania animacji/s w 1280 × 720 oraz 27 aktualizacji klatek próby i 24 wzorca/s. Sprawdzono przewijanie, obrót, wybraną korektę, pełny ekran, przywrócenie stanu i tryb zastępczy WebGL. Zobacz [demonstrację](s3-results.md#demonstracja-przestrzenna).

To rozszerzenie pokazuje zapisany ruch i skutki obliczone przez model. Nie wymaga trenowania avatara ani diffusion, a atrakcyjność prezentacji nie zastępuje oceny poprawności analizy.

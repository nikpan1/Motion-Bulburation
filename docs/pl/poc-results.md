# Wyniki rozwojowe i kolejny eksperyment

**Kontynuować po doprecyzowaniu integracji.** Obecny pipeline tworzy porównania, rekonstrukcję i propozycje sprawdzone przez model, z możliwością prześledzenia przesłanek. Potwierdza to wykonalność eksperymentu, a nie poprawę jakości wskazówek. Przed porównaniem kolejnych komponentów należy zachować jawne jednostki, konwencje źródeł, wyniki dla brakujących danych i identyczne reguły oceny. Poniższe prowizoryczne różnice względem danych referencyjnych nie służą wyborowi najlepszego modelu.

## Zakres i odtworzenie

Analiza obejmuje **33 rozwojowe przypadki widoków pochodzące z 18 fizycznych wykonań jednej osoby, PM_038/P4**, z P1 MediaPipe Full, K1 Rajagopal2016 i stałym R1 wyznaczonym z wejścia. Widoki tego samego wykonania nie są niezależnymi próbami ani osobami. Cztery przypadki wzorcowe są liczone osobno, bez wielokrotnego zliczania; trzy wykluczenia pozostają wpisami metadanych. Nie oceniano odłożonej osoby. [Zamrożony protokół](../../configs/comparison.json) używa dopasowania liniowego A0 z 101 próbkami postępu, progu propozycji 10° i pięciu kolejnych oryginalnych klatek wokół najgłębszej fazy.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation summarize-results --batch-dir data/poc/runs/s2-19 --output-dir data/poc/runs/s2-20
.venv/Scripts/python.exe -m pytest -q
```

Wszystkie poniższe liczby pochodzą z [results.json](../../data/poc/runs/s2-20/results.json). Pole `input_artifacts_sha256` zapisuje każdy użyty artefakt JSON, a `cases` łączy porównania z deskryptorami raportów i diagnostyką dopasowania. Podsumowanie sprawdza skróty pamięci podręcznej, zamrożony model i protokół, cechy źródłowe oraz dokładne odtworzenie dopasowania, propozycji i wskazówek w obu językach. Braki po nieudanym etapie pozostają niedostępnością; brak lub zmiana dowodu dla etapu deklarowanego jako kompletny powoduje błąd.

## Czas i dostępność danych

Pierwsza seria **częściowo korzystająca z pamięci podręcznej** trwała **474,74 s**: trafienia wystąpiły w 31/66 wywołań pozy i 31/66 wywołań IK, a wszystkie 31 walidacji B2 obliczono po raz pierwszy. Identyczne powtórzenie trwało **69,77 s**, z trafieniami 66/66 pozy, 66/66 IK i 31/31 walidacji. Są to zaobserwowane czasy lokalne, nie kontrolowany benchmark wydajności. Zapisane artefakty zachowują pierwotne czasy inferencji i solvera, które nie są doliczane jako nowe obliczenia. Źródła: `runtime`, [pierwsze podsumowanie](../../data/poc/runs/s2-19/history/summary-001.json) i [podsumowanie powtórzenia](../../data/poc/runs/s2-19/summary.json).

Wszystkie 33 oceniane próby mają raport B0. B1 i B2 mają po 31 kompletnych przebiegów i dwa jawne niepowodzenia. Kompletny przebieg może wstrzymać wskazówki. Mianownikiem pokrycia jest **2901 oryginalnych klatek widoków prób**; wielokrotnie używane klatki wzorców są wyłączone. Źródła: `case_outcomes`, `feature_coverage_queries`, `reconstruction`.

| Cecha próby | Wiarygodne klatki B0 | Wiarygodne klatki B1 |
| --- | ---: | ---: |
| Zgięcie lewego kolana | 2901 / 2901 | 2665 / 2901 |
| Zgięcie prawego kolana | 2795 / 2901 | 2665 / 2901 |
| Pochylenie tułowia | 0 / 2901 | 0 / 2901 |

Pochylenie tułowia pozostaje niedostępne z powodu niezweryfikowanej osi pionowej. Rekonstrukcja akceptuje 2665 klatek; 56 ma niewiarygodne obserwacje wejściowe, a 180 należy do dwóch przypadków, które nie przeszły przygotowania z powodu pokrycia poniżej ustalonego progu 80%. Oznacza to utratę dostępnych obserwacji geometrycznych względem B0, a nie dowód większej dokładności pozostałych pomiarów. Cztery unikatowe wzorce wnoszą osobno 284/284 zaakceptowane klatki.

## Rekonstrukcja i zadeklarowane kontrole modelu

Dla 21320 obliczonych odległości środków stawów prób od obserwacji wideo RMS wynosi **0,03342 natywnego m**, a największa pojedyncza odległość **0,11434 natywnego m**. Cztery unikatowe wzorce mają RMS **0,03282 natywnego m** dla 2272 odległości. RMS jest pierwiastkiem ze średniej kwadratów odległości środków stawów, połączonych ze wszystkich obliczonych klatek. Maksimum pojedynczego punktu nie jest RMS klatki używanym w regule akceptacji solvera. Liczby opisują dopasowanie w deklarowanej skali estymatora, nie dokładność pomiaru fizycznego ani błąd względem motion capture. Skala R1 jest oszacowana i pozostaje niezweryfikowana. Źródło: `reconstruction` i wskazane pamięci podręczne natywnego dopasowania.

Wszystkie **2665 obliczonych klatek prób** i **284 klatki wzorców** przechodzą zapisane kontrole zakresów, blokad i sprzężeń. Nie występują zapisane naruszenia zakresów ani blokad; maksymalna reszta sprzężenia wynosi 0 rad. Nieobliczone klatki nie są liczone jako przechodzące kontrole. Lokalna geometria ciała pozostaje niezmieniona we wszystkich 33 rekordach prób i czterech wzorcach. Pominięto zastępcze zakresy zależnych współrzędnych rzepki, sprawdzając zamiast tego ich sprzężenie. Są to ograniczenia modelu, nie zmierzone indywidualne granice anatomiczne.

B2 zaakceptował **40 pojedynczych propozycji**, obejmujących **200 ocen oryginalnych klatek**; wszystkie 200 przechodzi zapisane kontrole ograniczeń propozycji. Żadna propozycja nie została odfiltrowana w tej próbce rozwojowej. Największe zapisane powiązane przemieszczenie punktu wynosi **0,314879 natywnego m**, dla lewej kostki w `PM_038-r009-c17`, oryginalna klatka 980, propozycja `1dadb5d806f933f30717e2c8`. Zobacz `validation.maximum_landmark_effect` i [rzeczywisty zapis walidacji](../../data/poc/runs/s2-19/cases/PM_038-r009-c17/B2/validation.json). Nie sprawdzano kontaktu z podłożem, równowagi, dynamiki, zasadności klinicznej ani łącznego stosowania propozycji. Akceptacja nie potwierdza więc zasadności zastosowania korekty.

## Zmiany propozycji i wskazówek

Propozycje są łączone według przypadku i strony, ponieważ identyfikatory zależne od treści zmieniają się między B0 a B1. W 31 porównywalnych przypadkach znaleziono **37 par stron**: 26 ma mniejszą bezwzględną różnicę względem wzorca, a 11 większą po rekonstrukcji; żadna nie jest liczbowo niezmieniona. Żadna dopasowana propozycja nie zmienia kierunku, 14 par stron zmienia pozycję w rankingu, a 11 par korzysta z innego okna oryginalnej fazy. Dwie strony występują tylko w B0, trzy tylko w B1. Dwa nieudane przypadki B1 to niedostępne porównania, nie odfiltrowane propozycje. Źródło: `candidate_changes` i `cases[].candidate_changes`.

| Stan rekordu wskazówki | B0, 33 przypadki | B1, 31 przypadków | B2, 31 przypadków |
| --- | ---: | ---: | ---: |
| Propozycja / akceptacja przez kontrole modelu | 41 | 40 | 40 |
| Wstrzymanie | 7 | 5 | 5 |
| W tolerancji | 13 | 12 | 12 |

Są to liczby rekordów, nie przypadków; przypadek może mieć dwa rekordy dotyczące stron lub jeden rekord wstrzymania całej fazy. Różne mianowniki uniemożliwiają interpretację mniejszej liczby wstrzymań jako poprawy jakości. B2 zachowuje wszystkie 40 propozycji B1 i ich ranking. Dodaje możliwe do prześledzenia kontrole, ale w tej próbce nie wykazano korzyści z filtrowania. Źródło: `feedback_statuses`, `validation`.

Wszystkie **175 rekordów wskazówek**, obejmujących **350 tekstów PL/EN**, dokładnie odpowiada odtworzonym przesłankom; znaleziono zero rozbieżności. Sprawdza to zgodność tekstu z pomiarami, nie jasność, użyteczność ani poprawność korekt. Nie przeprowadzono oceny eksperckiej. Źródło: `text_evidence`.

## Konkretne przypadki

- **Mniejsza i większa różnica w tej samej fazie:** [PM_038-r002-c17](../../data/poc/runs/s2-19/cases/PM_038-r002-c17/report/report.pl.html), klatki 240-244. Propozycja dla prawego kolana zmienia się z −29,529° w B0 do −27,514° w B1, a dla lewego z −22,891° do −23,360°. Pokazuje to przeciwne zmiany liczbowe, nie potwierdzoną poprawę i pogorszenie wskazówek. Obie propozycje B1 przechodzą B2.
- **Niezmieniona decyzja:** [PM_038-r012-c17](../../data/poc/runs/s2-19/cases/PM_038-r012-c17/report/report.pl.html) ma dwa rekordy w tolerancji we wszystkich trzech wariantach i nie generuje propozycji zmiany.
- **Wstrzymana faza:** [PM_038-r002-c18](../../data/poc/runs/s2-19/cases/PM_038-r002-c18/report/report.pl.html) nie generuje sugestii z powodu niewiarygodnych obserwacji w wybranej najgłębszej fazie. B2 zachowuje wstrzymanie; nie jest to odrzucenie anatomiczne.
- **Utrata ścieżki rekonstrukcji:** `PM_038-r003-c18` i `PM_038-r010-c18` mają pokrycie wejściowe odpowiednio 68/90 i 62/90 klatek, poniżej 80%. Przygotowanie B1 kończy się niepowodzeniem, B2 jest niedostępne, a B0 pozostaje do wglądu. Zobacz wpisy w `cases` i wskazaną diagnostykę dopasowania.

## Wspólne cechy a natywne trajektorie referencyjne

Zweryfikowane miary względem prawdy referencyjnej pozostają **null**. Nie ustalono synchronizacji źródeł, jednostek ani mapowania anatomicznego. Osobna, jawnie prowizoryczna diagnostyka porównuje zgięcie kolan tej samej próby uzyskane z wideo z jej zapisaną natywną trajektorią referencyjną, a nie z nagraniem trenera/wzorca używanym do generowania sugestii.

Diagnostyka zakłada ten sam oryginalny wycinek klatek z indeksami od zera i granicami włącznie, próbkuje każdy przebieg do 101 punktów znormalizowanego postępu bez łączenia luk i wykorzystuje przecięcie wiarygodnych obserwacji B0, B1 i danych natywnych osobno dla każdego kolana. Oba warianty korzystają więc z tych samych **6094 próbek cech**. Natywne kąty wynikają z geometrii biodro-kolano-kostka; ich definicja kątowa nie wymaga przeliczenia długości, jednak zgodność anatomiczna i rzeczywista synchronizacja czasowa pozostają założeniami.

| Prowizoryczna różnica względem kąta natywnego | B0 | B1 |
| --- | ---: | ---: |
| MAE | 11,763° | 10,428° |
| RMSE | 13,819° | 12,338° |

Źródła: `provisional_native_angle_comparison`, `provisional_native_angles` dla przypadków i osobno oznaczone rekordy `data/poc/runs/s2-19/reference-diagnostic/`. Mniejsze liczby nie potwierdzają poprawy dokładności ani wskazówek i nie służyły do kalibracji, doboru progów ani wyboru modelu. Wspólna maska wiarygodności wyklucza także dwie nieudane rekonstrukcje, więc nie może przedstawiać ich brakujących wyników jako udanych pomiarów.

## Konieczne decyzje integracyjne

1. Zachować zamrożony protokół i wyniki dla brakujących danych podczas dodawania P2 i K2. Porównywać wspólne cechy geometryczne, nie podobnie nazwane współrzędne natywne. Przy każdej różnicy podawać pokrycie; nie obniżać niejawnie progów w celu odzyskania brakujących przypadków.
2. Jawnie oznaczyć znormalizowane, niemetryczne współrzędne podnoszenia P2 do 3D. Kątowa diagnostyka B0 może pozostać sensowna przy zadeklarowanych konwencjach, ale obecny kontrakt wejścia IK w natywnych metrach nie może przyjmować tych wartości jako metrów. Pozostawić podstawowe B1/B2 niedostępne do czasu określenia polityki skali wyłącznie z wejścia i jej walidacji; nie kalibrować na trajektoriach referencyjnych do oceny. Zachować też widoczną niepewność skali P1/R1.
3. Zweryfikować indeksowanie czasowe i mapowanie stawów przed interpretacją porównań natywnych jako dokładności. Obecna diagnostyka nie jest podstawą wyboru najlepszego komponentu ani strojenia przebiegu na odłożonych danych.
4. Zbadać zasłonięcia, dostępność stawów i regułę wymagającą kompletu stawów na danych rozwojowych przed przypisaniem niepowodzeń modelowi ciała. Zmiana reguły wymaga nowego zapisanego eksperymentu; ten krok niczego nie zmienia.
5. Traktować akceptację modelu jako ograniczony dowód zgodności strukturalnej. Duże przemieszczenie kostki uzasadnia późniejsze zbadanie wykonalności z uwzględnieniem kontaktu, ale nie dodajemy tu implementacji kontaktu, równowagi ani łącznych korekt. Ocena ekspercka pozostaje potrzebna do zbadania poprawy wskazówek.

Kolejne eksperymenty komponentowe są uzasadnione działającym pipeline'em i łańcuchem dowodów oraz możliwością zaobserwowania ograniczeń. Jest to rekomendacja kontynuacji kontrolowanego badania z dopracowaniem integracji, nie wdrożenia porad ani twierdzenia, że warstwa biomechaniczna poprawia jakość wskazówek.

Weryfikacja: **196 testów zaliczonych** na hoście, w tym siedem kontroli agregacji dotyczących integralności pamięci podręcznej i źródeł, niewielokrotnego liczenia wzorców, przypisania czasów, wspólnej maski wiarygodności i obsługi nieudanych etapów. Odnośniki dokumentacji działają.

# Lokalne wyniki S3

[English](../../en/development/s3-results.md)

S3 dopasowuje obserwacje, porównuje niezależnie dopasowane parametry OpenSim w zapisanym odwzorowaniu czasowym i przeszukuje ograniczone zmiany współrzędnych natywnych. Zapisuje skutki każdej ocenionej zmiany i tworzy polskie oraz angielskie wyjaśnienia na podstawie zapisanych dowodów. [Rejestr zadań S3](s3-model-guided-feedback.md) zawiera implementację i weryfikację komponentów.

## Lokalne odtworzenie

Polecenia korzystają z oryginalnych nagrań i sprawdzonych artefaktów pozy, kalibracji i dopasowań S2.26. Uruchom je w katalogu głównym repozytorium, w środowisku Python projektu.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation.s3_benchmark
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/draft.json --case PM_038-r015-c18 --case PM_038-r002-c17 --method dtw --method linear --output data/poc/runs/s3/local-demo
.venv/Scripts/python.exe -m motion_bulbulation.s3_evaluation compare --workers 6
.venv/Scripts/python.exe -m motion_bulbulation.s3_evaluation compatibility --case PM_038-r002-c17 --case PM_038-r015-c18 --workers 3
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/local-demo --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
```

[Zamrożona konfiguracja](../../../configs/s3/evaluation.json) określa zasady porównania P4. W katalogach przebiegów zapisano protokół, sumy kontrolne źródeł, oryginalne klatki, stany niedostępności i wyniki. Ponowne uruchomienie dwóch przypadków demonstracyjnych potwierdziło zgodność 55 sum kontrolnych źródeł i dowodów. Wygenerowane dane pozostają lokalne.

## Dopasowanie czasowe

W syntetycznym teście przed porównaniem ustalono znane odwzorowanie faz. Dla zmiennego tempa zejścia i wstawania błąd p95 wyniósł 7,59 próbki dla dopasowania liniowego i 0,45 dla DTW z promieniem 10. Przy stałym względnym tempie obie metody mieściły się w granicach precyzji numerycznej. DTW wstrzymał porównanie dla niejednoznacznej pauzy, braku wstawania, zmiany samej amplitudy i luki w obserwacjach. Przypadek samej amplitudy pokazuje ograniczenie dopasowywania czasu na podstawie kątów kolan.

Dla 33 par P4 ustalone progi dopuściły odpowiednio 0, 1 i 0 par przy promieniach 5, 10 i 15. Najczęstszymi przyczynami wstrzymania były wielokrotne dopasowania i lokalne rozciągnięcie. Dla tych nagrań brakuje znanego odwzorowania między klatkami, więc liczby opisują dostępność po zastosowaniu ustalonych progów. W zamrożonej ewaluacji pozostał promień 10. [Wyniki dopasowania](../../../data/poc/runs/s3/alignment-benchmark.json)

## Parametry modelu

Dostępne wielkości kątowe to obustronne natywne zgięcie kolana i kąt wyznaczony ze środków biodra, kolana i kostki modelu. Mają odrębne definicje. Przeszukiwanie ocenia skutki kątowe według znormalizowanych składników celu i regularyzacji oraz zachowuje każdy oceniony wariant. Wstrzymuje wynik przy niestabilnych danych, braku kontekstu granic lub wyczerpaniu budżetu. W próbie syntetycznej zmiana sprzężenia w modelu zmieniła wybraną grupę współrzędnych. Każdy zaakceptowany skutek oceniono oddzielnie.

W przypadku stabilności PM_038-r002-c17 i jego wzorca 151 klatek obu nagrań przeszło wyznaczone trzy próby stabilności w każdej ścieżce i modelu. Maksymalna obserwowana zmiana wyniosła 2,32 stopnia w P1 i 3,35 stopnia w P2. Biodra, tułów, wysokość nad podłożem i rotacja osiowa pozostały niedostępne jako parametry wskazówek. [Dowody stabilności](../../../data/poc/s3-interpretation-evidence.json)

## Porównanie kontrolowane

Zamrożona ewaluacja P1/K1 obejmuje 33 przypadki zgrupowane w 18 wykonań. W każdym warunku oba generatory otrzymały to samo zapisane dopasowanie i interpretację w oryginalnym czasie. Reguła pięciu klatek korzysta z kąta kolana wyznaczonego ze środków stawów modelu. Jej kandydaturę najpierw odwzorowano na ograniczoną zmianę natywną, a następnie sprawdzono według tych samych ograniczeń modelu i zasad ciągłości co kandydatury wyznaczone z pomocą modelu.

| Dopasowanie i generator | Z wybraną propozycją | Bez zmiany | Wstrzymane | Niedostępne |
| --- | ---: | ---: | ---: | ---: |
| Liniowe, reguła pięciu klatek | 2 | 5 | 24 | 2 |
| Liniowe, generator z modelem | 29 | 0 | 2 | 2 |
| DTW, reguła pięciu klatek | 0 | 1 | 0 | 32 |
| DTW, generator z modelem | 0 | 0 | 1 | 32 |

Analizę liniową ukończono dla 31 par. W dwóch brakowało odtwarzalnego dopasowania modelu dla próby. Żaden generator nie wybrał działania dla jednej dostępnej pary DTW. W wykonaniach z wybraną propozycją średnia redukcja funkcji celu dla dopasowania liniowego wyniosła 0,90 dla reguły pięciu klatek (2 wykonania) i 3,12 dla generatora z modelem (16 wykonań). Średnie podsumowują różne grupy wybranych wykonań według zamrożonej funkcji celu.

Przy dopasowaniu liniowym reguła pięciu klatek oceniła 683 zmienione stany i 266 odtworzeń bez zmiany w czasie 5,87 s. Generator z modelem ocenił 158 256 zmienionych stanów i 4 278 odtworzeń bez zmiany w czasie 908,58 s, zsumowanym dla równoległych procesów. Żaden epizod nie wyczerpał budżetu. Zweryfikowano wszystkie 3764 odsyłacze w 1474 stwierdzeniach i 79 wybranych działaniach. [Wyniki wszystkich warunków](../../../data/poc/runs/s3/evaluation/comparison.json)

## Zgodność ścieżek i modeli

Dla dwóch przypadków sprawdzono oba dopasowania w P1/K2, P2/K1 i P2/K2. Wszystkie sześć analiz liniowych ukończono z wiarygodnymi parametrami kolan i co najmniej jedną wybraną propozycją. P1/K2 dopuścił DTW dla PM_038-r015-c18 i wstrzymał propozycję w tym warunku. Pozostałe pięć porównań DTW było niedostępnych. Położenia i reszty P2 zachowują jednostkę długości uda kalibracyjnego. Kalibracja fizyczna P2 pozostaje niedostępna. [Wyniki zgodności](../../../data/poc/runs/s3/compatibility/compatibility.json)

## Interpretacja wyników

Wyniki potwierdzają działanie techniczne, odzyskanie znanego dopasowania w zadeklarowanych próbach syntetycznych i obliczoną w modelu bliskość wzorca na danych P4. P4 służyło do opracowania metody, a P5 sprawdzono w S2. Nie przeprowadzono niezależnej oceny zasadności, jasności ani bezpieczeństwa klinicznego wskazówek. Małe pokrycie DTW i obserwowalność parametrów poza kolanami pozostają otwartymi pytaniami badawczymi.

W Motion Lab wybierz PM_038-r015-c18 w P1/K1 i dopasowanie liniowe. Dwie oddzielne propozycje dla prawego kolana mają zapisane skutki. Widok DTW tej samej pary pokazuje dostępne dopasowanie bez epizodu kwalifikującego się do korekty. PM_038-r002-c17 pokazuje wstrzymaną ścieżkę DTW wraz z powodami. [Przebieg demonstracyjny](../../../data/poc/runs/s3/local-demo/summary.json)

## Demonstracja przestrzenna

W przeglądarce sprawdzono osiem etapów S3, obrót i zoom, wybór stawu, zapisane odwzorowanie DTW, widoki przed i po korekcie, pełny ekran i przywrócenie stanu z adresu powrotu. Wymuszona utrata kontekstu sprawdziła tryb zastępczy. Strona nie wysłała żądań do usług zewnętrznych. [Skrypt demonstracji](../../../tests/s3_browser_demo.cjs)

Przez 10 sekund na Windows, w Chrome, przy 1280 × 720, Ryzen 7 7800X3D i RTX 4070 Ti SUPER zmierzono około 144 wywołania animacji/s. Mediana odstępu wynosiła 6,9 ms, a p95 7,0 ms. Zlecanie rysowania WebGL przy adaptacyjnej szczegółowości zajmowało 0,2 ms według mediany i 0,3 ms według p95. Zmiany wyświetlanych klatek źródłowych wyniosły średnio 27/s dla próby i 24/s dla wzorca DTW. Częstotliwość wywołań przekroczyła cel 30 FPS. Częstotliwość różnych aktualizacji klatek źródłowych była poniżej 30/s. Nie mierzono osobno prezentacji klatek przez GPU. [Pomiary odtwarzania](../../../data/poc/s3-demonstration/playback-measurements.json)

Zapis sekwencji zawiera [film i punkty 2D](../../../data/poc/s3-demonstration/01-video-and-2d.png), [szkielet przestrzenny](../../../data/poc/s3-demonstration/02-spatial-estimate.png), [zapisane dopasowanie](../../../data/poc/s3-demonstration/03-saved-correspondence.png), [modele bryłowe](../../../data/poc/s3-demonstration/04-solid-models-and-joint.png) i [geometrię neutralną](../../../data/poc/s3-demonstration/05-neutral-body.png). [Oceniona korekta](../../../data/poc/s3-demonstration/06-evaluated-correction.png), [krótkie nagranie](../../../data/poc/s3-demonstration/recorded-model-effect.webm) i [zapisany punkt korekty](../../../data/poc/s3-demonstration/correction-point.json) pokazują jedną wybraną zmianę. [Przypadek wstrzymany](../../../data/poc/s3-demonstration/07-withheld-alignment.png) i [jego zapisany punkt](../../../data/poc/s3-demonstration/withheld-point.json) pokazują niedostępne porównanie DTW. Zapisane punkty zawierają adres lokalnego serwera użytego w demonstracji.

Testy Pythona przeszły po wczytaniu OpenSim przed pytest, co pozwoliło ominąć występujący sporadycznie błąd ładowania DLL w Windows. Niezależnie przeszły testy JavaScript i demonstracja w przeglądarce.

```powershell
.venv/Scripts/python.exe -c 'import opensim, pytest; raise SystemExit(pytest.main(["--basetemp", "data/poc/s3-final-preload"]))'
node --test tests/viewer.test.cjs
```

## Dopasowanie całego ciała i podgląd

Nowe analizy S3 używają `configs/s3/full-body.json`. Pierwotne porównanie P4 zachowuje `configs/s3/evaluation.json` z pierwotnym dopasowaniem modelu. Rekonstrukcja całego ciała korzysta z oryginalnych obserwacji pozy i tych samych stałych kalibracji osoby.

Odtwarzacz domyślnie zachowuje źródłową prędkość obu nagrań. Opcja **Wspólna faza ruchu** synchronizuje je według zapisanego dopasowania. W **Wyjaśnieniach** tekst, wybrany przedział i odsyłacze do danych są widoczne nad klipami. Przycisk **Pokaż porównaną chwilę** zatrzymuje oba filmy i przechodzi do zapisanej pary chwil.

Nowy lokalny przykład pokazuje nienakładające się powtórzenia PM_038-r018-c18 i PM_038-r011-c18. Oba odczytano z częstotliwością 30 kl./s. Dane zawierają odmienną adnotację dla każdej próby. Adnotacja dotyczy całego powtórzenia. [Instrukcja podglądu](../interactive-viewer.md)

Dopasowanie całego ciała korzysta z obserwacji barków, łokci i nadgarstków po obu stronach oraz punktów dłoni i stóp w P1, obok dotychczasowych punktów tułowia i nóg. W parze P1/K1 dopasowano i odtworzono 90 klatek próby i 71 wzorca. Oba łokcie w próbie miały podstawy do oceny odpowiednio w 88/90 i 90/90 klatkach. We wzorcu prawy łokieć miał wsparcie w 64/71 klatkach, a prawy nadgarstek w 49/71. Podgląd rozróżnia dopasowane, częściowo uzasadnione i założone ustawienia. K1/K2 nie mają osobnego stawu głowy ani palców. Obrót osiowy przedramion, kąty dłoni i stóp bez danych P2 oraz nieskalibrowana trajektoria bezwzględna pozostają założone lub niedostępne. Odtwarzacz i dane obejmują dopasowaną górę ciała. Dotychczasowe reguły wyznaczają korekty kolan. [Dowody dopasowania](../../../data/poc/runs/s3/full-body-fit-evidence.json)

Poprawione komunikaty podają czas od początku powtórzenia, stronę, kierunek, największą zmianę w modelu i przewidywaną średnią. Audyt odtworzył tekst na podstawie zamrożonych propozycji P4 i przeszedł 13 422 kontrole w 66 warunkach. Osobno sprawdzono zapisane komunikaty po dopasowaniu całego ciała. Przegląd jakościowy sześciu przykładów P4 i dwóch z dopasowaniem całego ciała wykazał, że dopasowanie czasowe może zdecydować o pojawieniu się wskazówki, a estymator pozy może zmienić stronę wybranego kolana. Niezależna ocena przydatności pozostaje otwarta. [Audyt P4](../../../data/poc/runs/s3/explanation-content-audit.json) · [Ocena przykładów](../../../data/poc/runs/s3/explanation-editorial-review.json)

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --case PM_038-r018-c18 --method linear --method dtw --output data/poc/runs/s3/full-body-replay
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/full-body-replay --case PM_038-r018-c18 --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
.venv/Scripts/python.exe -m motion_bulbulation.s3_explanation_audit --rerender
```

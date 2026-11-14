# Warianty techniczne i plan porównań

[English](../en/technical-variants.md)

[Implementacja S3](development/s3-results.md) wykorzystuje DTW z obserwacji przed interpretacją porównawczą, jawne parametry biomechaniczne i wyznaczanie korekt z pomocą modelu oraz identyfikowalnymi przewidywanymi efektami. P1/P2 i K1/K2 pozostają komponentami do ponownego użycia. Poniższy diagram i porównanie B0/B1/B2 zachowują projekt eksperymentu S2; S3 wprowadza osobne kontrakty i kontrolowane porównanie dopasowania oraz generatorów bez przepisywania wyników S2.

## Status i decyzja

To specyfikacja techniczna rozwijająca [architekturę](architecture.md) i [plan implementacji S2](development/s2-poc.md). Określa porównanie dostępnych, wytrenowanych estymatorów pozy oraz istniejących modeli biomechanicznych, najpierw osobno, a następnie w całych pipeline'ach. Własny model kinematyczny pozostaje późniejszą możliwością uzasadnioną zaobserwowanymi ograniczeniami. Lokalna implementacja obejmuje już obie ścieżki estymacji pozy i oba modele OpenSim; dokumentacja komponentów zawiera dokładne zasoby, środowiska i sumy kontrolne. Faktyczne obserwacje opisują [wyniki PoC](poc-results.md), [porównanie estymacji pozy](pose-comparison.md) i [porównanie modeli ciała](model-comparison.md). Poniższa specyfikacja zachowuje plan eksperymentów; samo wymienienie wariantu nie oznacza, że jego kalibracja lub ocena zakończyła się powodzeniem. Źródła sprawdzono 14 listopada 2026 r.

## Odniesienie do koncepcji autora

Autor zezwolił w tym zadaniu na odczyt `papers/concept/main.tex` i jego bibliografii. Koncept wskazuje już YOLO26 Pose połączone z MotionBERT, OpenSim IK jako początkową metodę rekonstrukcji oraz ponowne użycie modelu dopasowanego do osoby i konfiguracji solvera jako komponentu R1 podczas walidacji korekt. Zachowujemy te założenia. Koncept nie wybiera konkretnego modelu `.osim`; poniżsi kandydaci pozwalają ten wybór zbadać.

Zachowujemy również dopasowanie czasowe, pomiar różnic, propozycje korekt i uzasadnienia oparte na zapisanych przesłankach. Najpierw implementujemy deterministyczną regułę korekty, następnie rozważymy optymalizację numeryczną. Własny IK, ST-GNN, uczona edycja ruchu i opcjonalny LLM z konceptu pozostają późniejszymi eksperymentami. W S2 oddzielamy zmiany rekonstrukcji, walidacji i szeregowania, aby móc przypisać im obserwowane efekty.

## Pipeline i wymienne komponenty

Ten sam wybrany pipeline uruchamiamy osobno dla nagrania wzorcowego i nagrania użytkownika. Model ciała skalujemy oddzielnie dla każdej osoby.

```mermaid
flowchart TD
    V["Nagranie i wybrane powtórzenie"] --> MP["P1: MediaPipe Full"]
    V --> Y["P2: YOLO26s Pose, 2D"]
    Y --> MB["Adapter COCO do H36M i MotionBERT, 3D"]
    MP --> O["Adapter obserwacji: nazwy, klatki, jednostki, pewność"]
    MB --> O
    O --> B0["B0: cechy geometryczne"]
    O --> R["R1: skalowanie dla osoby i OpenSim IK"]
    K["K1: Rajagopal2016.osim\nK2: RajagopalLaiUhlrich2023.osim\nK3: Gait2392, później"] --> R
    R --> Q["Współrzędne stawowe, odtworzone punkty i reszty"]
    Q --> B1["B1: wspólne cechy geometryczne z odtworzonych punktów"]
    B0 --> A["A0: dopasowanie liniowe / A1: DTW z ograniczeniami"]
    B1 --> A
    A --> C["C0: reguła korekty / C1: później optymalizacja"]
    C --> B2["B2: walidacja proponowanej zmiany modelem i ograniczeniami R1"]
    R --> B2
    C --> F["B0/B1: wskazówki bez dodatkowej walidacji modelem"]
    B2 --> F
    F --> H["Rekordy przesłanek, wykresy i raport HTML"]
```

R1 zawiera właściwy model biomechaniczny, parametry osoby, mapowanie punktów i konfigurację dopasowania. OpenSim wykonuje obliczenia modelu i IK. SciPy, jeśli użyjemy go później do optymalizacji korekt, dostarcza optymalizator, a nie model ciała.

## Estymatory pozy i rekonstrukcja 3D

| ID | Konkretne zasoby | Rola i interfejs | Eksperyment |
| --- | --- | --- | --- |
| P1 | MediaPipe Pose Landmarker Full, `pose_landmarker_full.task` | Wideo na 33 punkty w obrazie i oszacowane punkty 3D; zachowujemy oba wyniki oraz znaczniki czasu. | Pierwszy adapter wideo i punkt odniesienia. |
| P1-L / P1-H | `pose_landmarker_lite.task` / `pose_landmarker_heavy.task` | Alternatywne rozmiary modelu w tym samym API. | Późniejsze porównanie szybkości i jakości. |
| P2 | Ultralytics `yolo26s-pose.pt` i katalog wag MotionBERT `FT_MB_lite_MB_ft_h36m_global_lite` | YOLO zwraca 17 punktów COCO w 2D; MotionBERT realizuje odtwarzanie 3D. | Druga kompletna ścieżka estymacji pozy. |
| P2-N | `yolo26n-pose.pt` z tymi samymi wagami MotionBERT | Zmieniamy wyłącznie rozmiar detektora 2D. | Późniejsze porównanie kosztu działania. |
| P3 | AlphaPose Fast Pose wytrenowany na Halpe z tymi samymi wagami MotionBERT | Estymator wejściowy z udokumentowanego przykładu inferencji MotionBERT. | Wariant diagnostyczny przy problemach z własnym mapowaniem YOLO. |

Źródła zasobów i interfejsów: [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker), [YOLO Pose](https://docs.ultralytics.com/tasks/pose), [Inferencja MotionBERT](https://github.com/Walter0807/MotionBERT/blob/main/docs/inference.md), [Konwencja wejścia MotionBERT](https://github.com/Walter0807/MotionBERT).

P2 wymaga naszego adaptera COCO do H36M, jawnego wyznaczania brakujących punktów, obsługi pewności i normalizacji wejścia. Zapisujemy, które punkty są obserwowane, a które wyliczone. Przed IK sprawdzamy skalę wyjścia wag, osie, konwencję początku układu, okna czasowe i obsługę ich brzegów. Samego YOLO nie opisujemy jako estymatora 3D.

Oszacowane współrzędne świata MediaPipe mają początek między biodrami. Nie wyznacza to płaszczyzny podłoża ani kalibracji kamera–świat dla naszych nagrań. Zachowujemy osobno wynik oryginalny i późniejsze przekształcenia. [Definicje współrzędnych MediaPipe](https://github.com/google-ai-edge/mediapipe/blob/master/docs/solutions/pose.md)

P1 i P2 porównujemy jako kompletne ścieżki estymacji pozy. Różnica obejmuje odtwarzanie 3D. Osobne porównanie 2D korzysta ze wspólnych punktów obrazu i referencji 2D ze zbioru. Późniejsze porównanie ze stałym MotionBERT może badać adaptery detektorów, ale obejmie też wpływ różnych mapowań punktów.

## Gotowe modele biomechaniczne

| ID | Konkretny plik modelu | Planowany eksperyment |
| --- | --- | --- |
| K1 | `Models/Rajagopal/Rajagopal2016.osim` | Początkowy model całego ciała i punkt odniesienia dla integracji. |
| K2 | `Models/Rajagopal/RajagopalLaiUhlrich2023.osim` | Powiązany model zmodyfikowany dla dużego zgięcia bioder i kolan; priorytetowy wariant porównawczy dla przysiadów. |
| K3 | `Models/Gait2392_Simbody/gait2392_millard2012muscle.osim` | Późniejsze porównanie z modelem kończyn dolnych i zbiorczym segmentem tułowia. |

K1 i K2 są dostępne w [oficjalnym pakiecie modeli Rajagopal](https://github.com/opensim-org/opensim-models/blob/master/Models/Rajagopal/README.txt). K2 zmienia też właściwości mięśni; S2 bada kinematykę, więc same takie zmiany nie muszą wpływać na wynik. [Pliki Gait2392](https://github.com/opensim-org/opensim-models/tree/master/Models/Gait2392_Simbody) udostępniają K3. Udokumentowane ograniczenia przy dużym zgięciu kolana przemawiają za traktowaniem go jako wariantu eksploracyjnego. [Katalog modeli OpenSim](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090607/Musculoskeletal+Models)

Dla każdego pliku odczytujemy segmenty, stawy, nazwy współrzędnych, zakresy, zablokowane współrzędne i więzy sprzęgające z pobranej rewizji. Najpierw oceniamy wspólne wyniki dla nóg i tułowia. Model o większej liczbie stopni swobody może być trudniejszy do jednoznacznego dopasowania do niewielu punktów obrazu. Nie wybieramy zwycięzcy na podstawie nazwy ani liczby mięśni.

## R1: integracja i ponowne użycie modelu

1. **Import modelu.** Wczytujemy dokładny zasób `.osim` przez OpenSim i zapisujemy jego sumę kontrolną, rewizję i zależności. Tworzymy jawny wykaz współrzędnych oraz polecenie kinematyki prostej. Przed dopasowaniem wideo sprawdzamy znaną pozę.
2. **Mapowanie obserwacji.** Definiujemy miejsca na modelu odpowiadające punktom obrazu, z przypisaniem do segmentu, lokalnymi przesunięciami lub opisaną konstrukcją środka stawu. Punkt biodra z estymatora nie jest automatycznie markerem mocap na skórze. Zapisujemy mapowanie dla pary estymator–model oraz wspólny podzbiór obserwacji do kontrolowanych porównań.
3. **Przygotowanie współrzędnych.** Ustalamy jednostki, osie, skrętność i translację początku układu. Jeśli nie znamy translacji absolutnej, stosujemy opisaną analizę względem początku szkieletu. Cechy zależne od grawitacji i sprawdzanie kontaktu z podłożem oznaczamy jako niedostępne, dopóki nie ustalimy ich układu odniesienia.
4. **Skalowanie dla osoby.** Korzystamy ze skalowania OpenSim z opisanymi współczynnikami segmentów lub odpowiednimi obserwacjami kalibracyjnymi. Proporcje szacujemy z wyznaczonego fragmentu wejścia do kalibracji albo jawnych pomiarów i zachowujemy między powtórzeniami. Zapisujemy braki danych kalibracyjnych. OpenSim obsługuje skalowanie na podstawie pomiarów i ręczne. [Dokumentacja skalowania](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089158/How+Scaling+Works)
5. **Kinematyka odwrotna.** Przygotowujemy trajektorie obserwacji, np. `.trc`, oraz zadania IK i uruchamiamy OpenSim `InverseKinematicsTool`. Ważona funkcja błędu dopasowania markerów służy wyznaczeniu współrzędnych uogólnionych. Zachowujemy współrzędne, odtworzone miejsca obserwacji, reszty dopasowania i niepowodzenia. [Dokumentacja IK](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090047/How+Inverse+Kinematics+Works)
6. **Sprawdzenie ograniczeń.** Odczytujemy i testujemy rzeczywiste działanie blokowania, ograniczania zakresów i sprzężeń w wybranym API. Sam zakres zapisany w pliku nie dowodzi, że każda operacja go egzekwuje. Niezależnie sprawdzamy wynikowe współrzędne i zapisujemy naruszenia. [Sterowanie współrzędnymi](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089256/Coordinate+Controls+and+Poses)
7. **Ponowne użycie przy walidacji korekt.** Zachowujemy ten sam skalowany model, mapowanie obserwacji i zadeklarowane ograniczenia dla danej osoby. Wprowadzamy proponowaną zmianę, wyznaczamy spójną konfigurację modelu i ponownie obliczamy punkty oraz cechy. Zapisujemy zmianę żądaną, uzyskaną, wyniki ograniczeń i przewidywaną różnicę cechy. Jeśli rzutowanie lub IK zmieni propozycję, traktujemy ją jako zmodyfikowanego kandydata wymagającego ponownej walidacji.

Zaczynamy od stałych, opisanych wag wiarygodnych obserwacji oraz jawnej reguły brakujących danych. Wagi zależne od pewności w każdej klatce lub regularyzacja czasowa wymagają osobno sprawdzonej implementacji solvera; nie zakładamy, że są standardową opcją narzędzia IK. Nieliczne punkty mogą nie określać rotacji osiowych. Nieobserwowalne współrzędne blokujemy lub wyłączamy na podstawie zapisanego założenia i oznaczamy jako niezmierzone.

S2 ocenia spójność kinematyczną. Siły mięśni, obciążenia stawów, siły kontaktu i efekty kliniczne pozostają poza tym eksperymentem. Udane dopasowanie lub dozwolony kąt nie stanowią niezależnej oceny poprawności ćwiczenia.

## Wspólne reprezentacje i artefakty

| Rekord | Wymagana zawartość |
| --- | --- |
| `ObservationSequence` | ID przypadku/osoby/widoku, oryginalne indeksy klatek i czas, punkty oryginalne i po mapowaniu, jednostki, osie, wymiarowość, pewność/widoczność, maska poprawności, oznaczenia punktów wyliczonych, identyfikacja estymatora i wag. |
| `PersonModel` | Plik i suma kontrolna modelu, współczynniki skali i ich źródło, mapowanie punktów, współrzędne swobodne/zablokowane, ograniczenia, fragment kalibracyjny, ustawienia solvera. |
| `Reconstruction` | Współrzędne modelu z jednostkami, odtworzone punkty, reszty dla poszczególnych punktów, maska zbieżności/niepowodzeń i wyniki sprawdzenia ograniczeń. |
| `FeatureSequence` | Nazwane definicje cech, jednostki, układ odniesienia, poprawność, źródło i mapowanie na oryginalny czas. |
| `CorrectionCandidate` | Reguła, strona, faza, wartość obserwowana/wzorcowa, proponowana zmiana współrzędnej/cechy, niepewność, walidacja i pomiary przed/po. |
| `RunManifest` | Sumy kontrolne wejść, podział danych, wzorce, konfiguracja, rewizje kodu/bibliotek, sumy kontrolne zasobów, sprzęt, czasy i lokalizacje wyników. |

Podstawową wspólną cechę kąta kolana liczymy tą samą formułą geometryczną z surowych punktów dla B0 i odtworzonych punktów dla B1/B2. Oryginalne współrzędne stawowe OpenSim przechowujemy osobno. Kąt z trzech punktów i współrzędna uogólniona modelu nie są zamienne bez wykazanej konwersji. Nachylenie tułowia definiujemy tylko przy dostępnej osi odniesienia.

Pobrane zasoby zapisujemy w `data/poc/models/`, a wyniki w `data/poc/runs/<run_id>/`. Wyniki estymacji pozy buforujemy niezależnie od dopasowania modelu. Klucz bufora dopasowania obejmuje obserwacje, sumę kontrolną modelu, skalowanie, mapowanie i ustawienia solvera. Czasy etapów bez bufora raportujemy osobno od czasu ponownego przebiegu z buforem. Przy niezgodnych zależnościach można użyć osobnych procesów i środowisk wymieniających te rekordy przez pliki. Początkowa aplikacja pozostaje lokalnym CLI w Pythonie z odczytem OpenCV, cechami NumPy i raportami Plotly/HTML.

## Warianty dopasowania, korekt i informacji zwrotnej

| ID | Implementacja | Kontrolowane porównanie |
| --- | --- | --- |
| A0 | Liniowe próbkowanie na postępie powtórzenia | Bazowe dopasowanie z zachowaniem oryginalnego czasu trwania. |
| A1 | `tslearn.metrics.dtw_path`, ograniczenie Sakoe–Chiby | Zmieniamy wyłącznie dopasowanie; skalowanie cech i promień zamrażamy na danych do opracowania metody. |
| C0 | Deterministyczna reguła odchylenia zgięcia kolana | Początkowy generator propozycji wspólny dla B1/B2. |
| C1 | Późniejsze poszukiwanie numeryczne, np. optymalizacja z ograniczeniami w SciPy | Poszukiwanie niewielkiej zmiany zmniejszającej zdefiniowaną rozbieżność; stały model ciała. |
| F0 | Deterministyczne szablony tekstu i wykresy powiązane z przesłankami | Te same zasady językowe dla wszystkich głównych wariantów. |

[Implementacja DTW](https://tslearn.readthedocs.io/en/stable/gen_modules/metrics/tslearn.metrics.dtw_path.html). C1 to propozycja integracji, a nie wytrenowany model korekt. Funkcję celu, wagi i zbiór dopuszczalnych rozwiązań trzeba określić przed implementacją. Soft-DTW, CasADi i uczone korekty z oryginalnego konceptu pozostają osobnymi późniejszymi eksperymentami zamiast jednoczesnych zmian B2.

W B2 walidujemy ten sam zbiór propozycji co w B1. Zmiana kolana może zmienić pozycje innych segmentów; zapisujemy te efekty. Sprawdzanie kontaktu stóp lub ciągłości trajektorii dodajemy dopiero z jawnymi definicjami i obserwowalnymi danymi. Nieobsługiwane sprawdzenia oznaczamy jako niewykonane. W głównym porównaniu B1/B2 utrzymujemy stałe szeregowanie; ponowne szeregowanie badamy osobno.

## Eksperymenty komponentowe i całego pipeline'u

| Eksperyment | Zmiana | Stałe elementy | Dowody |
| --- | --- | --- | --- |
| E1 | P1 względem P2 | Przypadki, definicje punktów referencji i przekształcenia do oceny | Błędy punktów 2D/3D, błąd wspólnych kątów, braki i czas działania. |
| E2 | K1 względem K2 | Buforowane obserwacje, wspólny podzbiór punktów, zasada skalowania, porównywalne ustawienia IK | Błędy rekonstrukcji, pokrycie, działanie ograniczeń i czas. |
| E3 | A0 względem A1 | Ścieżka pozy, wariant modelu ciała, cechy i reguła korekty | Ścieżki, zgodność faz, wygenerowane propozycje. |
| E4 | B0, B1, B2 | Ścieżka pozy, wybrany model dla B1/B2, kryteria, dopasowanie i prezentacja | Wpływ rekonstrukcji, a następnie dodatkowej walidacji propozycji. |
| E5 | Pełne kombinacje P1/P2 i K1/K2 | Zamrożony protokół danych, ustawienia A i C | Pośrednie miary jakości całego procesu, pokrycie, czas i interakcje. |

Sprawdzenia komponentów wykonujemy na części do opracowania metody w miarę dostępności wejść; tworzymy jeden działający pipeline od wideo do raportu z K1. Porównujemy K2 na buforowanych obserwacjach, następnie zamrażamy główne dopasowanie przed końcowymi porównaniami E4. E5 obejmuje dwie konfiguracje B0, po jednej dla ścieżki pozy, oraz osiem konfiguracji B1/B2, po jednej dla kombinacji pozy, modelu i wariantu biomechaniki: dziesięć unikalnych konfiguracji. Nie powielamy B0 dla każdego nieużywanego modelu. Różnice między dwoma kompletnymi pipeline'ami same nie wskazują przyczyny poprawy.

[Protokół próbki](data.md) przeznacza osobę 4 do opracowania metody, a osobę 5 do odłożonego sprawdzenia. Wszystkie widoki osoby pozostają razem. Zamrażamy reguły wyboru i strojenie przed porównaniami na odłożonej osobie. Kalibracja osoby wyłącznie z wejścia jest dopuszczalna według tej zamrożonej reguły; referencyjne trajektorie mocap nie mogą niejawnie dostarczać kalibracji lub brakujących współrzędnych przebiegowi opartemu na wideo. Taka diagnostyka otrzymuje osobno oznaczoną konfigurację.

Błędy punktów 3D raportujemy dopiero po opisaniu semantyki stawów, skali i dopuszczonego dopasowania. Jeśli skala metryczna pozostaje nieustalona, podajemy błędy znormalizowane i cechy kątowe zamiast dokładności w milimetrach. Wyniki po dopasowaniu podobieństwa podajemy osobno. Osobno raportujemy błędy kątów, reszty IK i wykluczenia; mała reszta dopasowania nie dowodzi poprawności anatomicznej. Porównujemy pokrycie korekt i zmiany ich kierunków oraz odróżniamy dopuszczalność w modelu od poprawności. Obecne etykiety opisują całe powtórzenia i nie walidują pojedynczych wskazówek. Dwie osoby pozwalają badać wykonalność, a nie dowodzić ogólnej przewagi rozwiązania.

## Kolejność wykonania i warunki decyzji

Pierwsze 20 kroków S2 opisuje jeden kompletny pipeline. S2.21 do S2.26 obejmują drugą ścieżkę pozy, drugi gotowy model, porównania komponentów i pełną macierz. Ich wykonalność można sprawdzać wcześnie według zmienionego grafu zależności i [zasad samodzielności](development/autonomous-execution.md). Wszystkie implementacje korzystają z tych samych kontraktów rekordów. Kandydat przechodzi przez stany `documented`, `assets acquired`, `smoke test passed`, `adapter verified` i `compared`; początkowo wszystkie mają jedynie stan `documented`.

Przed awansem zapisujemy źródło i rzeczywistą sumę kontrolną zasobu, warunki użycia, środowisko, minimalne polecenie, wynik i zmierzony czas. Nie zastępujemy modelu innym bez odnotowania zmiany. Brak wag lub nieudana instalacja to zapisana przeszkoda dla danego kandydata. Wiersz porównania bez udanego przebiegu pozostaje niedostępny.

Własny model rozważymy dopiero po opisaniu ograniczenia istniejących modeli, proponowanej zmiany i sposobu jej zbadania względem najlepszego działającego wariantu. Najnowsze podejścia zintegrowane z [przeglądu literatury](literature-review.md) pozostają późniejszą ścieżką porównania z własnymi wymaganiami dotyczącymi wejść i kalibracji.

Opisy dostarczane przez trenera i animacje korekt w postaci stickmana z użyciem modelu dyfuzyjnego zapisano osobno jako [możliwe rozszerzenia poza MVP](future-extensions.md).

# Adapter rekordu ruchu P2

[English](../en/p2-adapter.md)

S2.22 eksportuje osobno obserwacje COCO17 w oryginalnym obrazie i trajektorie H36M17 w natywnym układzie MotionBERT, zachowując źródło, oryginalne klatki i znaczniki czasu. Używa dokładnych zasobów i oddzielnego środowiska opisanych w [wykonalności P2](p2-feasibility.md). Skala metryczna pozostaje nieustalona. Natywny rekord 3D umożliwia jawnie oznaczoną diagnostykę kątów i jest odrzucany przez istniejący interfejs IK wymagający metrów.

## Polecenia i API

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose-p2 estimate-p2 --case PM_038-r002-c17
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose-p2 estimate-p2 --case PM_038-r001-c17
.venv/Scripts/python.exe -m pytest tests/test_p2_adapter.py -q
.venv/Scripts/python.exe -m pytest -q
```

`motion_bulbulation.p2_adapter.export_p2(dataset_root, manifest_path, case_id, output, *, python=Path('.venv-p2/Scripts/python.exe'), asset_root=Path('data/poc'), options=None)` zwraca klucz i informację o użyciu pamięci podręcznej, ścieżki rekordów/nakładki/danych natywnych, liczniki wyboru oraz oryginalne czasy inferencji. `--p2-python` zmienia interpreter. Nie dodano PyTorch do głównego środowiska. Przypadki wykluczone i held-out są odrzucane przed inferencją; tutaj przetworzono tylko dwa wskazane przypadki części rozwojowej.

`output/<cache-key>/` zawiera `image.json`, `world.json`, `overlay.jpg`, `native-detections.json`, `normalized-input.npy`, `native3d.npy`, `transforms.json`, `inference.json`, `request.json`, `worker.log` i `cache.json`. Nazwa `world.json` jest zgodna z istniejącym API; deklarowany układ to `motionbert_native`, a nie skalibrowane współrzędne świata.

## Mapowanie stawów i pewność

Rekord 2D zawiera 17 obserwowanych punktów COCO w pikselach, x w prawo i y w dół, bez punktów pochodnych. Kolejność 3D: miednica, prawe biodro/kolano/kostka, lewe biodro/kolano/kostka, kręgosłup, szyja, nos, głowa, lewy bark/łokieć/nadgarstek i prawy bark/łokieć/nadgarstek.

| Punkt H36M | Obserwacje COCO | Pochodny |
| --- | --- | --- |
| Miednica | Średnia lewego i prawego biodra | Tak |
| Kręgosłup | Średnia środka barków i środka bioder | Tak |
| Szyja | Średnia lewego i prawego barku | Tak |
| Głowa | Średnia oczu; przybliżenie, nie obserwowany wierzchołek głowy | Tak |
| Nos i stawy kończyn | Odpowiadający punkt COCO | Nie |

`transforms.json` opisuje składowe i semantykę każdego punktu; rekord 3D zawiera zgodne flagi punktów pochodnych. Połączenie zachowuje prowizoryczną konwersję Halpe niezależnie sprawdzoną w S2.21. Tablice wejścia zachowują pośrednią konwersję float32 testu i oficjalną kolejność H36M. Potwierdza to zgodność implementacji, nie anatomiczną równoważność z punktami motion capture.

Pewność rekordu 3D jest minimum pewności składowych obserwacji 2D. Opisuje wsparcie wejściowe, nie pewność MotionBERT ani skalibrowany błąd 3D. Dla zgodności z oficjalną konwersją sieciowa pewność kręgosłupa uśrednia kanały szyi i miednicy, natomiast maska poprawności używa minimum czterech składowych. Każda obserwacja wspierająca musi osiągnąć próg punktu, początkowo 0,5. Skończona predykcja z niedostatecznym wsparciem pozostaje w tablicy natywnej, lecz jest oznaczona jako niepoprawna w rekordzie. Obliczanie cech respektuje tę maskę.

## Wybór, normalizacja i okna czasowe

YOLO używa rozmiaru wejścia 640 i progu ramki 0,25. Wybór wymaga środka bioder w zamrożonym ROI manifestu i pewności co najmniej 0,5 dla obu bioder, kolan i kostek. Musi istnieć dokładnie jeden kwalifikujący się kandydat. Zachowane są wszystkie detekcje, wybrany indeks i powody odrzucenia. Brakujące/niejednoznaczne klatki zachowują miejsce, brakujące współrzędne i maski nieważności. Ta reguła kompletności jest surowsza od P1 i może zmniejszać pokrycie. Nie rozpoznaje tożsamości.

Normalizacja odpowiada [przypiętej funkcji oficjalnej](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/lib/utils/utils_data.py): zbierz zmapowane współrzędne o niezerowej pewności ze wszystkich wybranych klatek powtórzenia; wyznacz `s=max(xmax-xmin, ymax-ymin)` i `o=(minimum+maximum-s)/2`; zastosuj `clip(2*((xy-o)/s-0.5), -1, 1)` i konwersję float32. Granice, początek i skala pikselowa są zachowane osobno dla przypadku. Transformacje należą do metadanych, nie wspólnych opcji pary. Zdegenerowany obszar wstrzymuje lifting. Globalne granice mogą korzystać z obserwacji po obu stronach luki, lecz kontekst czasowy modelu nigdy nie przekracza luki.

Spójne wybrane klatki dzielone są na rozłączne okna do 243 klatek. Ostatnie krótsze okno pozostaje krótkie; nie ma dopełniania, interpolacji, duplikowania ani mieszania wyników. Braki, niejednoznaczności i niekolejne oryginalne indeksy dzielą kontekst modelu. Zachowano dokładny backbone i ścisłe ładowanie checkpointu. Predykcja uśrednia inferencję oryginalną i odbitą poziomo z oficjalną permutacją stron. Przy `rootrel=False` zerowane jest jedynie z korzenia pierwszej klatki każdego okna. Trajektoria nie jest centrowana osobno w każdej klatce; granice okien mogą powodować nieciągłości. Każde okno i klatka zerowania są zapisane.

## Jednostki natywne i pamięć podręczna

Rekord 3D deklaruje `units=model_normalized`, `coordinate_frame=motionbert_native`, `metric_ready=false`, jawną niepewność i `angular_diagnostic_only=true`. Nie można zmienić jednostek na metry przy zachowaniu tego układu natywnego. `extract_features` dopuszcza diagnostyczne kąty kolan 3D; projekcje obrazu 2D nadal są odrzucane. Pochylenie tułowia pozostaje niedostępne bez zweryfikowanej grawitacji. Nie użyto trajektorii referencyjnych ani skali ciała wyprowadzonej z celu ewaluacji. Schematy i pamięci podręczne P1 pozostają zgodne.

Tożsamość pamięci podręcznej obejmuje przypadek i SHA-256 filmu, manifest, ROI, dokładne skróty modeli/kodu źródłowego/konfiguracji, skróty implementacji, wersje oprogramowania, rewizję adaptera i opcje. Film i zasoby modeli są sprawdzane przed każdym odczytem. Trafienie wymaga ponownego sprawdzenia kompletu artefaktów i skrótów, schematów/pochodzenia/indeksów/czasów rekordów, zgodności tablicy natywnej oraz skończonych nieujemnych czasów inferencji. Uszkodzony lub niepełny wpis jest obliczany ponownie. Pochodzenie pary spełnia istniejący kontrakt porównania i weryfikacji źródeł raportu.

Limit procesu zapisuje się przed uruchomieniem: `min(1800, max(120, int(60 + 2.5*frame_count)))` sekund. Jest to dwudziestokrotny margines względem testu S2.21 poniżej 10 sekund dla 80 klatek, z zapasem na start. Inferencja pozostaje lokalna z istniejącą izolacją ustawień i pamięci podręcznych.

## Dowody weryfikacji

`data/poc/runs/s2-22/summary.json` zapisuje pierwsze eksporty, sprawdzone powtórne odczyty, cechy powiązane ze źródłem, zgodne sygnatury pary i niezależne porównanie wyniku oficjalnego. Nakładki wybranej osoby dla obu przypadków sprawdzono wizualnie.

| Przypadek | Oryginalne klatki | Wybrane | Poprawne cechy kolan | Czas procesu | Obliczenia YOLO / lifting |
| --- | --- | --- | --- | --- | --- |
| Wejście PM_038-r002-c17 | 201 do 280 | 80/80 | 80/80 każdej strony | 3,341 s | 2,260 / 0,038 s |
| Referencja PM_038-r001-c17 | 130 do 200 | 71/71 | 71/71 każdej strony | 3,055 s | 2,135 / 0,028 s |

Oba ponowne odczyty trafiły do pamięci podręcznej z niezmienionymi pierwotnymi czasami. Pomiary obliczeń CUDA synchronizują urządzenie; czas procesu obejmuje też inicjalizację, dekodowanie i serializację. Są to pomiary integracji, nie porównanie szybkości P1/P2.

Natywny wynik 80 klatek dokładnie odpowiada `data/poc/runs/s2-21/real-motionbert/X3D.npy` z niezależnie uruchomionego oficjalnego skryptu: maksymalna różnica bezwzględna 0 przy tolerancji `1e-5`. Zapisano oba pliki i ich skróty. Sprawdza to mapowanie, normalizację, uśrednianie odbicia i konwencję korzenia krótkiego okna względem kodu oficjalnego; nie potwierdza dokładności metrycznej.

Wszystkie 228 testów na hoście przeszło, w tym 22 testy adaptera P2: mapowanie, pewność wejściowa, brakujące/niejednoznaczne klatki, granice 243/244/486 klatek, luki indeksów, blokady jednostek/IK, tożsamość pamięci podręcznej dla źródeł/konfiguracji/ROI/oprogramowania, uszkodzone artefakty/czasy i blokada held-out. S2.22 nie uruchamiał pełnej partii rozwojowej ani ewaluacji held-out.

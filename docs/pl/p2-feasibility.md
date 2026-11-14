# Test wykonalności P2 w formacie natywnym

[English](../en/p2-feasibility.md)

S2.21 uruchamia lokalnie dokładnie YOLO26s Pose oraz `FT_MB_lite_MB_ft_h36m_global_lite`. Oba modele generują rzeczywiste wyniki inferencji. Jest to dowód dostępności z prowizorycznym połączeniem dla filmu; zweryfikowany adapter rekordu ruchu z pamięcią podręczną należy do S2.22. Inferencja nie korzysta z uczestnika 5 ani trajektorii motion capture.

## Odtworzenie

Oddzielne `.venv-p2` używa CPython 3.11.15, torch 2.11.0+cu128, torchvision 0.26.0+cu128 oraz ultralytics 8.4.212. `requirements-p2.txt` przypina pełne przetestowane środowisko. Główne `.venv` pozostaje bez zmian. CUDA sprawdzono na NVIDIA GeForce RTX 4070 Ti SUPER (16 GB). Ten test wymaga CUDA, ponieważ oryginalny skrypt ładuje klucze DataParallel; zgodność z CPU nie została potwierdzona.

```powershell
uv --cache-dir .uv-cache venv .venv-p2 --python 3.11.15
uv --cache-dir .uv-cache pip install --python .venv-p2/Scripts/python.exe torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128
uv --cache-dir .uv-cache pip install --python .venv-p2/Scripts/python.exe -r requirements-p2.txt
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-21 p2-smoke --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

`p2_smoke.py` sprawdza lub pobiera przypięte zasoby, rozpakowuje kod, zapisuje poprawki zgodności i uruchamia `p2_worker.py` w osobnym interpreterze. Przypadki held-out i wykluczone odrzuca przed pobieraniem. Ustawienia i pamięci podręczne matplotlib oraz torch pozostają w `data/poc/`; synchronizacja Ultralytics jest wyłączona, a inferencja używa plików lokalnych. Pobieranie kontroluje wolne miejsce. Po teście pozostało około 30,98 GiB, zgodnie z miękkim limitem 15 GiB dodatkowych danych i rezerwą 10 GiB.

## Dokładne zasoby

| Zasób | Źródło i SHA-256 |
| --- | --- |
| YOLO26s Pose | [Oficjalne wydanie](https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s-pose.pt), zasób 340096240, 24 151 790 bajtów; `a083adb42303728ae14c4bd6bd56d80da46f82fb2564dbd6f31dcc92ea321646`, zgodny ze skrótem wydawcy. |
| Checkpoint MotionBERT | [Kopia autora](https://huggingface.co/walterzhu/MotionBERT/resolve/370a9196aa3c89198b134c82476143b01c0fb32c/checkpoint/pose3d/FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin), 64 099 897 bajtów; `9811155371db4ca5d20f31a36a232d41012e12e1333882888a564d741861148f`, zgodny z metadanymi LFS. |
| Kod MotionBERT | [Przypięte archiwum](https://codeload.github.com/Walter0807/MotionBERT/zip/705d3a95354db8bdb696b3492e47a3b5537174ff); `8976c56aecc45550aa0c6dfb0d13950cc660d224afd3b92f4d1bdd7248fee30d`. |
| Konfiguracja modelu | `configs/pose3d/MB_ft_h36m_global_lite.yaml`; `672bb3ae05e89966acfbf395d601c7a22df0d2c038942d8ac0e585bce23dc8da`. |

Kod deklaruje [Apache 2.0](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/LICENSE). Ultralytics opisuje [AGPL-3.0 i licencjonowanie komercyjne](https://www.ultralytics.com/license). Odnośniki zachowują warunki źródeł; test nie potwierdza osobnego uprawnienia do redystrybucji checkpointu.

Architektura pozostaje oficjalna: DSTformer, 256 wymiarów cech, głębokość 5, osiem głów, 17 stawów, maksymalnie 243 klatki, uśrednianie odbicia i `rootrel=False`. Ścisłe ładowanie wag powiodło się. Nie podstawiono mniejszego detektora ani innego checkpointu.

## Oficjalny przykład i zgodność

[Oficjalny przykład](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/docs/inference.md) uruchamia `infer_wild.py` z metadanymi filmu i JSON Halpe26. Archiwum nie zawiera przykładowych detekcji. Niezależnie uruchamiamy ten skrypt na deterministycznych, lokalnie wygenerowanych 16 klatkach Halpe26 i odpowiadającym filmie. To syntetyczne wejście testowe, nie oficjalne dane przykładu ani wynik AlphaPose.

Odtwarzalna funkcja poprawek zmienia wyłącznie następujące szczegóły zgodności, zapisując skróty oryginałów i wersji poprawionych w `request.json` oraz `summary.json`:

- Zeruje liczbę procesów DataLoader i usuwa opcje prefetch/persistence, aby uniknąć uruchamiania procesów Windows z nieosłoniętego punktu wejścia.
- Dodaje `weights_only=False` dla zaufanego historycznego checkpointu sprawdzonego skrótem w nowym PyTorch.
- Pomija nieużywany import siatki SMPL w rendererze. Renderowanie szkieletu pozostaje bez zmian; zależności i zasoby siatki nie są potrzebne.

## Obserwacje i ograniczenia

Artefakty zapisano w `data/poc/runs/s2-21/`. `yolo-native.json` zachowuje wszystkie 80 klatek, oryginalne indeksy 201 do 280, znaczniki czasu oraz natywne współrzędne i pewności COCO17 każdej detekcji. YOLO przewiduje piksele 2D, nie 3D. Przy rozmiarze wejścia 640 i progu ramki 0,25 wykrywał centralną osobę oraz częściowego kandydata przy krawędzi w każdej klatce. Nakładki dla 201, 240 i 280 sprawdzono wizualnie.

Pierwszy wariant wymagający jednej ramki odrzucił tę niejednoznaczność. Jawna reguła testu wymaga teraz środka bioder wewnątrz ROI manifestu oraz pewności co najmniej 0,5 dla obu bioder, kolan i kostek, przy dokładnie jednej kwalifikującej się detekcji. Indeks 0 wybrano we wszystkich 80 klatkach. Ta konserwatywna reguła kompletności może obniżać pokrycie względem P1 i wymaga oceny w S2.22.

Na potrzeby rzeczywistego liftingu COCO17 skopiowano do pozycji Halpe 0 do 16. Przybliżeniem głowy jest środek oczu, szyi środek barków, a miednicy środek bioder; pewność punktu pochodnego jest minimum pewności składowych. Nieużywane pozycje stóp są zerowe. Oficjalna konwersja Halpe do H36M i normalizacja całej sekwencji `crop_scale([1,1])` działają bez zmian. Jest to jawne prowizoryczne mapowanie, zwłaszcza głowy, a nie zweryfikowana zgodność anatomiczna.

`official-motionbert/X3D.npy` zawiera skończony, niestały wynik 16 x 17 x 3 z niezależnego wejścia syntetycznego. `real-motionbert/X3D.npy` zawiera skończony, niestały wynik 80 x 17 x 3 z rzeczywistych detekcji YOLO. Zachowano oba oficjalne filmy renderowane; syntetyczny render zdekodowano i sprawdzono wizualnie. Krótkie sekwencje nie wymagają dopełniania ani wielu okien. Granice dłuższych okien pozostają zadaniem S2.22.

Jeden pomiar wykazał 2,907 s wszystkich wywołań predykcji YOLO, w tym 2,302 s pierwszego wywołania; szczytowa zaalokowana pamięć CUDA wyniosła 102 408 704 bajty. Czas oficjalnego liftingu z importami i renderowaniem wyniósł 3,810 s dla wejścia syntetycznego oraz 6,868 s dla rzeczywistego powtórzenia. Kolejne uruchomienia zapisują własne czasy w `summary.json`; to pomiary testu dostępności, nie porównanie szybkości.

Wynik MotionBERT pozostaje w natywnych znormalizowanych współrzędnych związanych z obrazem. Wejściowe x wskazuje w prawo, y w dół; skala metryczna, grawitacja i fizyczna interpretacja osi głębokości pozostają niezweryfikowane. Przy `rootrel=False` oficjalny skrypt zeruje tylko z korzenia pierwszej klatki, a nie centruje każdej klatki. Nie wolno oznaczać wyniku jako metrów ani podawać go bezpośrednio do metrycznego IK. Skończone wartości nie dowodzą dokładności ani przewagi modelu.

Pełny zestaw przeszedł 206 testów, obejmujących uszkodzone zasoby, zmianę kontekstu poprawki kodu, blokadę held-out, pewności punktów pochodnych oraz odrzucanie niejednoznacznych, niekompletnych i znajdujących się poza ROI detekcji.

# Import natywnych trajektorii referencyjnych

[English](../en/reference-adapter.md)

`src/motion_bulbulation/reference_adapter.py` importuje wybrane powtórzenie do osobnych plików `MovementRecord` 3D i 2D. Sprawdza zamrożony manifest, tożsamość audytu, sumy źródeł, etykiety stawów i granice anotacji. Import podzbioru odłożonego pozostaje domyślnie wyłączony.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-7 import-reference --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

Rzeczywiste uruchomienie utworzyło `reference-3d.json` i `reference-2d.json`, każdy z 80 klatkami o indeksach od 201 do 280. Wszystkie wybrane współrzędne, wartości krańcowe i czwarty składnik 3D porównano bezpośrednio z wycinkiem NPY `[201:281]`; były identyczne. Wszystkie 45 testów przeszło.

Pozycje 3D zachowują jednostki i osie `dataset_native`, bez konwersji. Czwarty składnik pozostaje osobno w `extras.native_fourth_component`. Pozycje 2D zachowują piksele i tożsamość kamery, z jawną informacją o niepotwierdzonym dopasowaniu projekcji. Oba wyniki mają rodzaj źródła `reference`, zachowują natywne nazwy stawów i sumy źródeł oraz deklarują `diagnostic_only: true` i `reference_metrics_ready: false`.

Wspólne mapowanie nóg to `LeftUpLeg` na `left_hip`, `LeftLeg` na `left_knee`, `LeftFoot` na `left_ankle`, symetrycznie dla prawej strony. `LeftArm`/`RightArm`, początki ramion, wstępnie dostarczają środki stawów barkowych. `LeftShoulder`/`RightShoulder` pozostają osobnymi natywnymi etykietami łańcucha obojczyka. Uzasadnienie mapowania i jego niepotwierdzony status anatomiczny są zapisywane z każdym rekordem.

Zakończono implementację importera i kontrolę dokładnych wartości, nie wyjaśnienie semantyki źródła. Wycinek liczony od zera z końcem włącznie pozostaje konwencją eksperymentalną; jednostki 3D, osie globalne, synchronizacja i projekcja 2D na obraz pozostają nierozstrzygnięte. Rekordy umożliwiają jawnie oznaczoną diagnostykę niezależną od jednostek, nie potwierdzoną metryczną ocenę pozy ani cechy względem grawitacji.

API: `import_reference(dataset_root, manifest_path, audit_path, case_id, dimension=3)` zwraca jeden rekord; `export_reference(...)` zapisuje oba wymiary. Wykluczone przypadki wymagają jawnego wyjątku diagnostycznego.

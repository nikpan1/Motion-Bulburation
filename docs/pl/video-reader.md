# Czytnik powtórzenia z filmu

[English](../en/video-reader.md)

`src/motion_bulbulation/video_reader.py` sprawdza sumę zamrożonego manifestu i wybranego filmu, przechodzi do żądanej klatki początkowej oraz kontroluje pozycję dekodera w całym przedziale z końcem włącznie. Odrzuca brakujące lub zmienione filmy, niepoprawne granice i nieoczekiwane błędy dekodowania. Przypadki wykluczone i odłożone wymagają jawnego włączenia diagnostyki lub oceny końcowej.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-5 inspect-repetition --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

Rzeczywiste uruchomienie odczytało dokładnie 80 klatek, od 201 do 280, ze znacznikami czasu `indeks / 30` sekund. Dwa odczyty zwróciły identyczne indeksy. Wyeksportowane `first.jpg` i `last.jpg` sprawdzono wizualnie: oba obrazy przedstawiają oczekiwaną osobę i kamerę; `repetition.json` zachowuje przypisanie indeksów do czasu i pochodzenie źródeł. Potwierdza to zadeklarowaną eksperymentalną konwencję filmu, nie nierozstrzygniętą synchronizację z mocap.

Adaptery mogą wywołać `load_manifest(path)`, `get_case(manifest, case_id)`, a następnie `iter_repetition(dataset_root, case)`. Każda `VideoFrame` zawiera `index`, `timestamp_s` i zdekodowaną tablicę `bgr`. Iterator nie przechowuje całego powtórzenia; `read_repetition` w razie potrzeby zwraca listę. Przy wyborze przypadków należy użyć `get_case`, aby zastosować kontrolę wykluczeń i podzbioru odłożonego.

Wszystkie 24 testy przeszły, w tym granice z końcem włącznie, pojedyncza ostatnia klatka, zachowanie czasu, identyczne ponowne dekodowanie, zmodyfikowany manifest, zmieniony/przycięty/brakujący film i jawne wyjątki od wyboru przypadków.

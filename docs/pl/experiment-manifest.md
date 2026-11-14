# Zamrożony manifest próbki

[English](../en/experiment-manifest.md)

`src/motion_bulbulation/experiment_manifest.py` zamraża `data/poc/manifest.json` na podstawie audytu S2.3. Przed zapisem ponownie sprawdza sumy kontrolne źródeł i zgodność anotacji. Zmienione źródło jest odrzucane; inna zawartość istniejącego manifestu wymaga nowego katalogu wynikowego. Powtórzenie polecenia zachowuje identyczną treść i jej semantyczne SHA-256.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc freeze-manifest
.venv/Scripts/python.exe -m pytest -q
```

Wszystkie 40 wykonań i 80 przypadków kamerowych pozostaje zapisanych. Identyfikatory mają postać `PM_038-r001-c17`. Uczestnik 4 dostarcza przypadki rozwojowe, a uczestnik 5 odłożone. Oba ujęcia wykonania trafiają do tego samego podzbioru. Wzorcem każdej grupy kamery i orientacji zostaje najwcześniejsze poprawne, kwalifikujące się wykonanie rozwojowe; grupowanie zachowuje źródłową etykietę `cam17_orientation`, bez wymyślania etykiet orientacji Camera18.

Wybrano powtórzenia 1 i 11 z PM_038, każde z obu kamer. Oba ujęcia tych wykonań są wyłączone z ocenianych prób. Każda niezerowa anotacja dodatkowej osoby wyklucza przypadek danej kamery; błąd mocap wyklucza oba ujęcia. Brak zgodnego wzorca lub granice poza prowizorycznym zakresem klatek także powodują jawne wykluczenie. Wynik to cztery wzorce, 33 próby rozwojowe, 34 odłożone i dziewięć wykluczeń. Kwalifikacja prób pozostaje wstępna do sprawdzenia widoczności pozy i tożsamości osoby.

Sprawdzono klatki rozwojowych kandydatów 130 i 1380 z obu kamer; ćwicząca osoba jest widoczna w całości. Plansza inspekcyjna znajduje się w `data/poc/manifest-inspection/development-references.jpg`. Wybór dotyczy jedynej anotowanej osoby ćwiczącej na pełnym obrazie; adaptery pozy muszą odrzucać niejednoznaczną tożsamość. Do wyboru nie użyto obrazów ani inferencji uczestnika odłożonego.

Manifest zachowuje anotacje źródłowe, kamerę, sumy kontrolne, oryginalne granice, identyfikatory wzorców, wykluczenia i uzasadnienie wyboru. Numeracja filmu od zera z końcem włącznie jest założeniem eksperymentalnym przejętym z [audytu](data-format.md), nie potwierdzoną synchronizacją źródłową. Metryki referencyjne pozostają niedostępne. Przechodzi osiemnaście testów automatycznych, obejmujących rozdział uczestników, brak przecieku wzorców, wykluczenia pojedynczych kamer, deterministyczną kolejność i odrzucenie zmienionych źródeł lub anotacji.

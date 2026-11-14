# Adapter ruchu z obrazu

[English](../en/pose-adapter.md)

S2.8 łączy [sprawdzony model MediaPipe Full](pose-feasibility.md) ze strumieniowym czytnikiem powtórzeń i `MovementRecord`. Uruchom z katalogu głównego repozytorium:

```powershell
.venv/Scripts/motion-bulbulation.exe --output-dir data/poc/pose estimate-pose --case PM_038-r002-c17
.venv/Scripts/motion-bulbulation.exe --output-dir data/poc/pose estimate-pose --case PM_038-r001-c17
.venv/Scripts/python.exe -m pytest -q
```

`export_pose(dataset_root, manifest_path, case_id, model, output, options=None, ...)` w `src/motion_bulbulation/pose_adapter.py` zwraca ścieżki `world.json`, `image.json`, `overlay.jpg` i klucz cache. Trajektorie wczytuje `MovementRecord.load(path)`. Przypadki odłożone i wykluczone wymagają jawnych nadpisań. Klatki HD są przetwarzane pojedynczo; w pamięci pozostają jedynie tablice punktów.

## Wybór osoby i obserwacje

Inferencja przetwarza pełny oryginalny obraz w trybie VIDEO z maksymalnie dwiema wykrytymi osobami. ROI manifestu ma postać znormalizowaną `[lewo, góra, prawo, dół]`. Dokładnie jeden wykryty środek bioder musi znajdować się wewnątrz. Brak kandydatów daje `missing_or_outside_roi`; dwóch daje `ambiguous`. Obie sytuacje zachowują oryginalną klatkę i czas z brakującymi współrzędnymi oraz fałszywą maską ważności. To zachowawcza reguła wyboru osoby wskazanej w adnotacji, a nie rozpoznawanie tożsamości; niewykryte osoby i zmiana osoby pozostają ograniczeniami. Filtrowanie ROI nie przycina ani nie skaluje obrazu.

Oba rekordy używają 33 kanonicznych nazw z `LANDMARK_NAMES`. Rekord world zawiera estymowane metry w natywnym układzie MediaPipe o początku między biodrami. Nie ustala grawitacji, orientacji względem laboratorium ani dokładności metrycznej. Osobny rekord obrazu zawiera znormalizowane x/y oryginalnego obrazu; względne z obrazu jest celowo pominięte. Oryginalne indeksy i dokładne czasy `index / fps` zostają zachowane; zaokrąglone milisekundy trafiają tylko do API modelu. Synchronizacja adnotacji zbioru pozostaje prowizoryczna, zgodnie z audytem.

`confidence` zachowuje visibility. `extras.presence` zachowuje odrębne prawdopodobieństwo obecności. Punkt jest ważny, gdy współrzędne są skończone i oba wyniki wynoszą co najmniej 0,5. Współrzędne o niskiej pewności pozostają dostępne z maską nieważności; brak lub niejednoznaczność pozy daje serializowane współrzędne i wyniki null. Wyniki nie są skalibrowanym błędem geometrycznym. Domyślne progi detekcji i śledzenia również wynoszą 0,5. Własne progi można przekazać w opcjach API; zmieniają klucz cache.

## Integralność cache i weryfikacja

Nazwa katalogu cache jest sumą SHA-256 pełnego przypadku manifestu, hasha manifestu, hasha modelu, opcji, wersji oprogramowania i rewizji adaptera. Obejmuje to sumę nagrania, osobę/ROI i wybrany zakres. Każde wywołanie ponownie oblicza sumę źródłowego wideo i sprawdza przypięty model przed odczytem cache. Zmienione zamrożone wejścia są odrzucane. Trafienie wymaga zgodnych sum rekordów/nakładki, poprawnych rekordów ruchu oraz dokładnych oryginalnych indeksów/czasów; uszkodzony lub niekompletny wpis jest obliczany ponownie.

2026-11-14 przypadek `PM_038-r002-c17` dał 80 klatek (od 201 do 280), wszystkie z wybraną osobą, z czasem inferencji 1,799 s. Wzorzec `PM_038-r001-c17` dał 71 klatek (od 130 do 200), wszystkie z wybraną osobą, z czasem inferencji 1,479 s. Ważność punktów world wyniosła odpowiednio 100% i 99,957%; obserwacje kolan były ważne w obu pełnych przebiegach. Sprawdzono obie nakładki pierwszej klatki względem widocznej osoby. Potwierdza to wybór na tych podglądach, a nie dokładność anatomiczną w całym ruchu. Powtórzenie obu poleceń zwróciło `cache_hit: true`.

Przeszły 53 testy, w tym niejednoznaczność/brak osoby w ROI, zmiany klucza dla wejścia/ROI/modelu/oprogramowania/opcji, odtworzenie uszkodzonego cache i odrzucenie zmienionego wideo/modelu mimo istniejącego cache. Wyniki pozostają ignorowane w `data/poc/pose/`; adapter nie korzysta z referencyjnego motion capture.

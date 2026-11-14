# Uruchamianie lokalne

[English](../en/runtime.md)

## Uruchomienie zaimplementowanego PoC

Pipeline udostępnia osobne polecenia estymacji pozy, wyznaczania cech, wyrównania ruchu, dopasowania modelu, walidacji propozycji i generowania raportów. [Przebieg wsadowy](batch-runner.md) opisuje początkową ścieżkę P1, a [końcowa macierz wariantów](variant-matrix.md) obejmuje obie ścieżki estymacji i oba modele ciała, w tym osobną niemetryczną diagnostykę P2.

Po przygotowaniu opisanych środowisk, zasobów modeli i zamrożonego manifestu próbki uruchom pełny eksperyment z katalogu głównego repozytorium:

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-26 run-matrix
```

Przy ponownym uruchomieniu polecenie weryfikuje istniejące dowody i zapisuje lokalne indeksy w obu językach w katalogu wynikowym. Dokumentacja macierzy wyjaśnia nieukończone warianty podstawowe i rozróżnia zakończenie wykonania od dostępności użytecznej rekonstrukcji. Polecenie wykorzystuje część odłożoną do oceny według zamrożonego protokołu; zmiana ustawień badania wymaga osobnego, jawnie zadeklarowanego eksperymentu.

## Środowisko

S2.1 tworzy instalowalny pakiet Pythona, walidowaną konfigurację TOML i punkt wejścia CLI. `check-config` sprawdza konfigurację i zapisuje jej pochodzenie. S2.2 dodaje [sprawdzenie rzeczywistej inferencji MediaPipe](pose-feasibility.md) przez `pose-smoke`.

Korzystamy z Pythona 3.11 w środowisku lokalnym projektu. Sprawdzonym interpreterem jest CPython 3.11.15 pobrany przez uv. Bieżąca [instrukcja instalacji MediaPipe dla Pythona](https://developers.google.com/edge/mediapipe/solutions/setup_python) wymienia wersje 3.9 do 3.14; wybór 3.11 to punkt startowy zgodności planowanych integracji, a nie twierdzenie o braku obsługi 3.14. Zależności konkretnych modeli sprawdzamy w odpowiadających im zadaniach S2.

Z katalogu głównego repozytorium w PowerShell:

```powershell
$env:UV_PYTHON_INSTALL_DIR = Join-Path (Get-Location) '.python'
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.uv-cache'
uv python install 3.11 --no-bin --no-registry
uv sync --frozen --link-mode copy
.venv/Scripts/motion-bulbulation.exe --help
```

Interpreter, środowiska wirtualne i bufory są ignorowane przez Git. W obecnej ograniczonej sesji Windows utworzenie dowiązania interpretera przez uv wymagało wywołania narzędzia z podwyższonymi uprawnieniami; instalacja pozostaje wewnątrz projektu, a polecenie wyłącza globalną rejestrację programu i wpisów rejestru. `uv.lock` przypina zależności uruchomieniowe i deweloperskie, w tym MediaPipe i OpenCV contrib dla S2.2.

## Polecenie konfiguracji

```powershell
.venv/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-1 check-config
```

Równoważny punkt wejścia modułu to `.venv/Scripts/python.exe -m motion_bulbulation`. Ścieżki konfiguracji w `[paths]` są liczone względem katalogu pliku TOML. `--output-dir` jest liczony względem bieżącego katalogu i zastępuje `paths.output_root`.

Polecenie zapisuje `configuration.json` zawierający znormalizowaną konfigurację, wersję pakietu i SHA-256 pliku źródłowego, a następnie wypisuje wynik JSON. Sprawdza wymagane pola, typy, nieznane opcje i rozłączność identyfikatorów osób. Nie sprawdza jeszcze istnienia ani semantyki zbioru. Błędy trafiają na stderr z kodem wyjścia 2, wraz ze wskazaniem poprawy dla brakującego pliku konfiguracji; udana walidacja zwraca 0.

## Weryfikacja

```powershell
.venv/Scripts/python.exe -m pytest -q
```

Weryfikacja S2.1: przeszło pięć testów obejmujących pomoc bez konfiguracji, brakującą konfigurację bez zapisu wyników, rozwiązywanie ścieżek i nadpisanie wyjścia, nakładające się identyfikatory osób oraz błędny TOML. Wywołanie CLI z brakującą ścieżką zwróciło 2, komunikat wskazujący poprawę i brak stosu błędu.

Osobne świeże środowisko również zainstalowało zbudowany pakiet oraz uruchomiło pomoc i walidację konfiguracji:

```powershell
uv venv .venv-check --python 3.11
uv pip install --python .venv-check/Scripts/python.exe .
.venv-check/Scripts/motion-bulbulation.exe --help
.venv-check/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-1-fresh check-config
```

Lokalne wyniki weryfikacji znajdują się w `data/poc/runs/s2-1/` i `data/poc/runs/s2-1-fresh/`. Wszystkie wygenerowane dane pozostają poza Git.

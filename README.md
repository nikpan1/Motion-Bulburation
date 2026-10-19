# PhaseLens

Repozytorium pracy magisterskiej dotyczącej **generycznego porównywania demonstracji ćwiczenia z wykonaniem użytkownika i wyjaśniania wykrytych różnic**.

Wybrany kierunek: **koncepcja 06 — PhaseLens**, zatwierdzona 18.10.2026. Nazwa odnosi się do faz ruchu. Temat nadrzędny: „Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej”.

## Zacznij tutaj

- [PhaseLens — zakres i następny etap](docs/phaselens/README.md).
- [Abstrakt rozwiązania i pipeline](docs/phaselens/abstrakt-rozwiazania.md) ([HTML](docs/phaselens/abstrakt-rozwiazania.html)) oraz [nagranie demonstracyjne](docs/phaselens/visualization/phaselens-demo.mp4).
- [Praca magisterska w LaTeX-u i PDF](docs/phaselens/thesis/latex/README.md).
- [Plany rozwoju 1–10 — po angielsku](.ai/Development%20Plans/README.md), w tym pięć nowych etapów lokalnego GPU, rzeczywistych danych i playgroundu. Zacznij kontynuację od [Planu 6](.ai/Development%20Plans/06-local-gpu-and-real-data-foundation.md).
- [Pełny raport PhaseLens — Markdown](docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md) i [HTML](docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.html).
- [Wszystkie 10 koncepcji i oba przewodniki](docs/README.md) oraz [lokalny indeks HTML](docs/index.html).
- [Decyzja o wyborze koncepcji](docs/decisions/0001-wybor-phaselens.md).

## Stan projektu

Opublikowano raporty, historie researchu, źródła, wizualizacje oraz uruchamialne demonstratory obu serii. Wykonano [Plan 1 fundamentów](.ai/Development%20Plans/01-foundations-research-and-data.md), [Plan 2 obserwacji pozy](.ai/Development%20Plans/02-video-and-pose-observation.md) i [Plan 3 dopasowania oraz baseline’ów](.ai/Development%20Plans/03-temporal-alignment-and-baselines.md). Dwa rzeczywiste filmy przetworzono do sekwencji 2D z oryginalnymi czasami klatek, maskami braków i manifestami. [Porównywarka offline](docs/phaselens/comparison-baselines.md) udostępnia resampling, DTW i wariant z ograniczeniami, lokalne różnice ruchu oraz osobny wynik czasowy. [Bramka Planu 3](docs/phaselens/evidence/P3-12-baseline-gate.md) opisuje wyniki i ograniczenia. [Plan 4](.ai/Development%20Plans/04-learning-and-explainable-feedback.md) jest w toku: trenowany dwugłowicowy model, analiza interwencji oraz renderer dowodów działają jako [diagnostyka inżynierska](docs/phaselens/evidence/P4-01-through-P4-11-engineering.md). Wycinki użyte do porównania pochodzą z **jednego nagrania**; film „incorrect” nie zawiera pełnego powtórzenia. Zbiór z prawami do treningu i rzetelnej oceny nadal trzeba pozyskać, więc feedback z modelu uczonego na syntetycznych sygnałach jest zablokowany. Syntetyczny test lokalizacji przedziału baseline'u wykazał wynik poniżej ustalonego kryterium.

Główne pytanie PhaseLens: jak dopasować odpowiadające sobie fazy ćwiczenia, oddzielić zmianę tempa od zmiany wykonania i pokazać dowód uzasadniający feedback? Nowe ćwiczenie ma być określane przez demonstrację, bez ręcznego dopisywania progów kątowych dla każdej nazwy ćwiczenia.

## Struktura

```text
.ai/Development Plans/         pięć planów z checkpointami i dziennikiem dowodów
docs/
  README.md                     katalog wszystkich raportów
  index.html                    przegląd dokumentacji w przeglądarce
  phaselens/                    wybrany kierunek i zakres implementacji
  decisions/                    zapis decyzji projektowych
  biopose_koncepcje/             koncepcje 01–05 i pierwszy przewodnik
  biopose_porownanie_cwiczen/    koncepcje 06–10 i drugi przewodnik
scripts/                        kontrola i odtwarzanie dokumentacji
requirements-docs.txt           zależności narzędzi i demonstratorów
```

W każdym folderze koncepcji zachowano `raport/`, `research/`, `wizualizacje/` i `demo/`. Pozostałe koncepcje są archiwum rozważonych kierunków. Dalszy rozwój dotyczy PhaseLens.

## Czytanie HTML

Po sklonowaniu repozytorium otwórz `docs/index.html` w przeglądarce albo uruchom:

```bash
python -m http.server 8000 --directory docs
```

Następnie otwórz `http://localhost:8000`. GitHub wyświetla Markdown bezpośrednio; pliki HTML w widoku kodu repozytorium wymagają pobrania lub lokalnego serwera. Ta publikacja nie konfiguruje zewnętrznego hostingu.

## Kontrola dokumentacji

Podstawowa kontrola struktury, lokalnych linków i manifestów nie wymaga dodatkowych pakietów:

```bash
python scripts/docs.py check
```

Odtwarzanie raportów i sprawdzenie wyników demonstratorów (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-docs.txt
python scripts/docs.py check --research
```

Na Windows aktywuj środowisko przez `.venv\Scripts\activate`. Pozostałe polecenia: [scripts/README.md](scripts/README.md).

## Demonstrator PhaseLens

Podstawowy pakiet badawczy można zainstalować w Pythonie 3.12:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m phaselens --help
.venv/bin/python -m pytest
```

Manifest danych i audyt podziału są rozwijane w [planie fundamentów](.ai/Development%20Plans/01-foundations-research-and-data.md). Lokalnych nagrań i wyników nie dodajemy do Git; służy do tego ignorowany katalog `.artifacts/`.

```bash
python docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/demo.py --out .artifacts/phaselens-demo
```

Demonstrator pokazuje dopasowanie DTW i lokalną różnicę na sygnałach syntetycznych. [Ekstraktor pozy z RGB](docs/phaselens/observation-extraction.md) jest już połączony z osobną [porównywarką Planu 3](docs/phaselens/comparison-baselines.md). Model dwugłowicowy wytrenowano na danych syntetycznych, ale jego feedback na realnych nagraniach pozostaje zablokowany do czasu kalibracji i oceny ekspertów. Szczegóły wcześniejszego demonstratora i zapisane wyniki znajdują się w [jego instrukcji](docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md).

Warunki dostępu do zewnętrznych danych i modeli opisano w raportach. Repozytorium nie zawiera chronionych zbiorów, nagrań uczestników ani checkpointów z zewnętrznych projektów.

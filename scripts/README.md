# Narzędzia dokumentacji

Polecenia uruchamiaj z katalogu głównego repozytorium. Python 3.12 jest wersją używaną do odtworzenia demonstratorów.

## Kontrola bez dodatkowych zależności

```bash
python scripts/docs.py check
```

Sprawdza 10 raportów i 2 przewodniki w obu formatach, lokalne linki, kotwice HTML, zapis wyboru PhaseLens i manifesty SHA-256 obu zestawów. Nie pobiera zewnętrznych stron.

## Odtwarzanie i pełna kontrola

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-docs.txt
python scripts/docs.py check --research
```

Na Windows aktywacja: `.venv\Scripts\activate`. Wariant `--research` dodatkowo uruchamia istniejące walidatory obu zestawów i niezależnie przelicza główne metryki z zapisanych danych. Nie trenuje modeli ani nie odtwarza eksperymentów na ludziach.

```bash
python scripts/docs.py build
```

Buduje raporty z szablonów `docs/*/narzedzia/tresci`, aktualizuje katalog HTML z `docs/README.md`, odświeża manifesty i sprawdza wynik. Używa istniejących wyników demonstratorów; nie wykonuje ich ponownie. Zmiany treści raportów wprowadzaj w szablonach, ponieważ pliki finalne są nadpisywane przez generator.

## Zmiany samej nawigacji lub artefaktów

```bash
python scripts/docs.py index
python scripts/docs.py manifests
python scripts/docs.py check
```

`index` wymaga Markdown, a `manifests` i podstawowe `check` korzystają wyłącznie z biblioteki standardowej. Manifesty odświeżaj po świadomych zmianach plików, nie w celu pominięcia nieoczekiwanych rozbieżności.

## Demonstratory i podgląd

Uruchamiaj demonstratory zgodnie z ich README. Parametr `--out .artifacts/nazwa` pozwala zachować nowe wyniki bez nadpisywania opublikowanej próbki. Po celowej aktualizacji wyników opublikowanych zbuduj raporty ponownie, uruchom walidatory i odśwież manifesty.

Skrypty `docs/*/narzedzia/preview_html.py` są opcjonalne: wymagają Playwright i przeglądarki Chromium. W zapisanym środowisku użyto `/usr/bin/chromium`; na innym systemie dopasuj ścieżkę przeglądarki. Raporty i demonstratory nie zależą od Playwright.

Archiwa ZIP, lokalne środowiska, cache Pythona i pliki `.artifacts/` są ignorowane przez Git. Starsze linki do katalogów raportów mogą pozostać lokalnymi dowiązaniami zgodności; wersjonowane materiały znajdują się w `docs/`.

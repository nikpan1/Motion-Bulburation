# Budowa i kontrola opracowania

Python 3.12. Z katalogu głównego pakietu:

```bash
python -m pip install -r narzedzia/requirements-build.txt
python narzedzia/setup_demos.py
python 06_fazy_i_roznice/demo/demo.py
python 07_minimalna_korekta/demo/demo.py
python 08_uzasadniony_feedback/demo/demo.py
python 09_roznica_czy_perspektywa/demo/demo.py
python 10_intencja_trenera/demo/demo.py
python narzedzia/build_reports.py
python narzedzia/validate_package.py
```

`setup_demos.py` kopiuje aktualny rdzeń do pięciu osobnych folderów; nie wykonuje eksperymentów. Domyślne ziarno to 20261018. Nowe logi można zapisać przez przekierowanie stdout do `demo/uruchomienie.txt` we właściwym folderze. Przy ograniczonym CPU można ustawić `OPENBLAS_NUM_THREADS=1`.

`build_reports.py` korzysta z `tresci/`, `sources.py`, `render.py` i wyników JSON. Nadpisuje generowane raporty oraz historie researchu. Tekst Markdown i HTML powstaje z jednego źródła, a ilustracje HTML są osadzone jako data URI.

`validate_package.py` sprawdza kompletność, linki, integralność wyników i niezależnie przelicza główne metryki. `preview_html.py` to opcjonalna kontrola w Chromium (wymaga osobno Playwright i przeglądarki). Sprawdza komputer, telefon, obrazy, motyw i wyszukiwarkę kierunków. Nie jest zależnością czytania raportów ani uruchamiania demonstratorów.

`package.py` generuje manifest SHA-256 i ZIP obok katalogu pakietu. Zawiera materiały opracowania, bez wirtualnych środowisk, cache Pythona ani chronionych danych. Nie pobiera źródeł i nie publikuje niczego w sieci.

# Biomechanika × wizja komputerowa × wyjaśnialność

Pakiet pięciu koncepcji prac magisterskich. Opracowano 18.10.2026.

Każdy raport kończy się przykładem aplikacji produkcyjnej: opisem odbiorcy, scenariuszem użycia, funkcjami, zakresem pierwszej wersji i architekturą wdrożenia. Przewodnik zawiera także porównanie pięciu proponowanych aplikacji.

**Zacznij od [index.html](index.html)** albo pełnego przewodnika: [HTML](00_przewodnik/raport/raport.html) / [Markdown](00_przewodnik/raport/raport.md).

## Organizacja

```text
00_przewodnik/                  porównanie i wspólny rejestr źródeł
01_audyt_korekty/               wyjaśnianie wpływu ograniczeń
02_niepewnosc_i_odmowa/         kalibracja całego pipeline
03_personalizacja_ruchu/        zachowanie cech osobniczych
04_kontakt_z_podlozem/          niepewne warunki fizyczne
05_aktywna_ergonomia/           wybór dodatkowej obserwacji
  raport/raport.md              kompletny tekst
  raport/raport.html            samodzielny, atrakcyjny HTML offline
  research/                    historia, zapytania, źródła i macierz dowodów
  demo/demo.py                 niezależny skrypt syntetyczny
  demo/requirements.txt        wersje użytych bibliotek
  demo/uruchomienie.txt         zapis faktycznego wykonania
  demo/wyniki/                  JSON, NPZ, SVG, PNG
  wizualizacje/pipeline.svg     planowana architektura
narzedzia/                     źródła raportów i skrypty składania pakietu
```

Raporty HTML zawierają obrazy, style i JavaScript w pliku. Po otwarciu lokalnie działają bez internetu; połączenia wymagają jedynie linki do publikacji. Każdy Markdown zawiera wszystkie ważne informacje także w tekście i tabelach; ilustracje są plikami obok. Wersja HTML ma motyw jasny/ciemny, spis treści, pasek postępu oraz styl wydruku.

## Uruchomienie demo

Z głównego folderu pakietu, w Pythonie 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r 01_audyt_korekty/demo/requirements.txt
python 01_audyt_korekty/demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Analogicznie uruchamia się pozostałe cztery skrypty. Wszystkie używają tego samego zestawu zależności. Po instalacji nie potrzebują internetu, GPU, wag modeli ani kont. `--out /sciezka` pozwala zapisać wyniki w innym folderze.

**Demonstratory nie są pełnymi systemami RGB.** Dane są syntetyczne. Raporty precyzyjnie rozdzielają, co zostało uruchomione, co jest wynikiem cudzej publikacji, a co dopiero będzie implementowane. Do danych rzeczywistych i modeli nie dołączono licencji ani nie uzyskano dostępu w imieniu użytkownika.

## Odtworzenie raportów

```bash
python -m pip install -r narzedzia/requirements-build.txt
python narzedzia/build_demos.py
python narzedzia/build_reports.py
python narzedzia/validate_package.py
```

Pierwszy skrypt regeneruje demonstratory oraz ich wyniki. Drugi składa Markdown i HTML z plików w `narzedzia/tresci`, a trzeci weryfikuje spójność. Dokument [walidacja.json](00_przewodnik/research/walidacja.json) opisuje wykonane kontrole. [manifest_sha256.txt](manifest_sha256.txt) umożliwia sprawdzenie kompletności po rozpakowaniu.

Wykonane demonstracje: Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8. Łącznie: pięć koncepcji, przewodnik, 28 wybranych źródeł i dziesięć głównych wizualizacji (pięć architektur i pięć dwupanelowych wykresów wyników).

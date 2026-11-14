# Istniejący model OpenSim K1

[English](../en/opensim-model.md)

## Plik modelu i uruchomienie

S2.12 używa rzeczywistego modelu `Rajagopal2016.osim` przez OpenSim 4.6 w istniejącym środowisku Python 3.11. Pakiet zgłasza kompilację `4.6-2026-06-22-85aaf64`; zależności utrwala `uv.lock`. Ten sposób instalacji opisuje oficjalna [instrukcja dla Pythona](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53085346/Scripting+in+Python).

[Oficjalny pakiet modelu](https://github.com/opensim-org/opensim-models/blob/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Rajagopal/README.txt) pochodzi z rewizji repozytorium `d9b05d470b1a481c222372c85b75772faf8f7792`. Plik o rozmiarze 874820 bajtów ma SHA-256 `3f5c5f23e486073f2ad2aa4a4967ffe2fcdd582b1e355512bc54f70c36376bf4`. Pobieranie sprawdza tę sumę. Pliki pozostają w ignorowanym `data/poc/models/`; siatki wizualizacyjne nie są potrzebne do obliczeń kinematyki bez interfejsu graficznego. Metadane pakietu OpenSim podają Apache 2.0. Nie znaleziono jawnej licencji samego pliku modelu w przypiętym repozytorium/pakiecie, a pierwotna strona SimTK zwróciła 403; warunki redystrybucji modelu pozostają niezweryfikowane. Repozytorium nie rozpowszechnia tego pliku.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-12 model-smoke
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-12/custom model-forward --coordinates configs/k1-forward.json
.venv/Scripts/python.exe -m pytest -q
```

## Struktura modelu i mapowanie obserwacji

Model zawiera 22 bryły, 39 współrzędnych uogólnionych i dwa liniowe sprzężenia rzepki. `inventory.json` zapisuje każdą bryłę, zakres/wartość domyślną/blokadę/ograniczanie współrzędnej, sprzężenie i zamocowanie obserwacji. Współrzędne obrotowe są w radianach, a przesunięcia w metrach. Dwie zależne współrzędne rzepki dziedziczą jednostki kątowe ze sprzężeń kolanowych; ich szerokie zakresy zastępcze są jawnie pomijane podczas sprawdzania zakresów, natomiast sprawdzane są reszty sprzężeń.

Adapter mapuje osiem obserwacji na początki układów rodzica stawów: `hip_l/r`, `walker_knee_l/r`, `ankle_l/r` i `acromial_l/r` odpowiadają wspólnym biodrom, kolanom, kostkom i barkom. Inwentarz zawiera ścieżkę układu, przypisaną bryłę i lokalne przesunięcie. Te punkty przybliżają środki stawów; nie potwierdzono ich tożsamości z punktami powierzchni ciała wykrywanymi w filmie.

Sztywność punktów lokalnych bryły i stałość odległości między środkami stawów to różne własności. Oryginalny model kolana zawiera przesunięcia zależne od kąta. W sprawdzonej zmianie zgięcia odległość biodro-kolano pozostaje stała, a kolano-kostka zmienia się, ponieważ wybrane punkty leżą po obu stronach przesuwającego się stawu. Późniejsze dopasowanie ma zachować skalę i lokalną geometrię modelu oraz raportować tę oczekiwaną zmienność odległości, zamiast zastępować model zawiasem.

## Weryfikacja i ograniczenia

Konfiguracje neutralna i zgięta dają skończone rekordy ruchu. Natywne współrzędne kolana 0 i 1 rad dają geometryczne zgięcie około 1,049 i 56,849 stopnia po obu stronach. Natywna współrzędna jest więc zapisywana oddzielnie od cechy geometrycznej.

Pomiar zachowania API potwierdził, że setter bez wymuszania ograniczeń może przekroczyć zapisany zakres. Składanie stanu z włączonym ograniczaniem ogranicza wartość, zablokowany ruch podskokowy pozostaje zerowy, a składanie stanu realizuje sprzężenie rzepki. Adapter dodatkowo odrzuca żądania spoza zakresu oraz zmiany współrzędnych zablokowanych i zależnych przed składaniem stanu, a następnie raportuje zrealizowane wartości i reszty. Testy dotyczą ograniczeń zadanych w modelu, a nie indywidualnych granic anatomicznych. Zobacz oficjalny opis [sterowania współrzędnymi](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089256/Coordinate+Controls+and+Poses).

W `data/poc/runs/s2-12/` zapisano `inventory.json`, `forward.json`, `features.json`, `constraints.json` i `summary.json`. Wszystkie 109 testów przeszło, w tym zachowanie modelu, sztywność punktów, przesunięcia kolana, rzeczywiste działanie ograniczeń, izolacja stanów, zmienione pliki i ochrona wejść przed nadpisaniem. Ten krok nie realizuje jeszcze IK, skalowania dla osoby ani wnioskowania o siłach i kontakcie. Zweryfikowany pion modelu dotyczy wyłącznie syntetycznych wyników modelu; nie kalibruje filmu.

## API

`OpenSimModel` udostępnia `inventory()`, `evaluate(coordinates)`, `landmarks(state)`, `coordinate_values(state)`, `constraint_report(state)` i `forward_record(configurations)`. `ensure_k1` pobiera przypięty plik. Zmieniony model wymaga własnej oczekiwanej sumy i jawnego pochodzenia. `model-forward` przyjmuje listę słowników natywnych współrzędnych w JSON; przykład znajduje się w `configs/k1-forward.json`.

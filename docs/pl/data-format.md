# Audyt formatu próbki

[English](../en/data-format.md)

S2.3 implementuje polecenie `audit-data` w `src/motion_bulbulation/data_audit.py`. Odczytuje próbkę bez jej zmieniania, sprawdza wszystkie pobrane pliki względem lokalnego manifestu, przechodzi przez wszystkie klatki filmów, kontroluje sześć tablic stawów 30 FPS i porównuje 40 wybranych anotacji z oryginalną tabelą.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc audit-data
.venv/Scripts/python.exe -m pytest -q
```

Wynik maszynowy trafia do `data/poc/audit.json`. Kod wyjścia 0 oznacza poprawną integralność, przy możliwych ostrzeżeniach semantycznych; kod 1 oznacza błędy danych wykryte w audycie, a kod 2 niepoprawną konfigurację lub niedostępny plik wymagany do rozpoczęcia audytu. Ścieżka wyniku wewnątrz katalogu danych źródłowych jest odrzucana.

## Zaobserwowany wynik

Wszystkie 20 plików manifestu zgadza się pod względem rozmiaru i SHA-256. Cztery filmy są dekodowane z częstotliwością 30 FPS. Sześć tablic 30 FPS zawiera oczekiwane 26 stawów i wyłącznie wartości skończone. Wszystkie 40 anotacji odpowiada wyborowi z tabeli źródłowej: 27 poprawnych i 13 niepoprawnych wykonań. Ich granice mieszczą się w danych przy obu możliwych podstawach numeracji.

| Nagranie | Klatki filmu, każda kamera | Klatki stawów, każda tablica | Zakres anotacji |
| --- | ---: | ---: | --- |
| PM_038 | 2474 | 2475 | od 130 do 2350 |
| PM_043 | 3464 | 3464 | od 335 do 3340 |

Różnicę dla PM_038 potwierdza dekodowanie, nie tylko metadane kontenera. Jej lokalizacja jest nieznana, więc importer nie może po cichu przycinać ani przesuwać trajektorii. Audyt nie ocenia ruchu ze zbioru odłożonego ani nie dobiera parametrów na podstawie uczestnika 5.

## Semantyka i ograniczenia

[Opis wydania v1](https://zenodo.org/records/13305826) określa anotacje 30 FPS, 26 stawów szkieletu, projekcje w pikselach i tożsamość kamer. `joints_names.txt` podaje kolejność stawów. `Segmentation.txt` opisuje pierwszą i ostatnią klatkę powtórzenia, co wspiera włączenie ostatniej klatki do zakresu, ale nie określa numeracji od zera lub jedynki.

Wstępna diagnostyka wyłącznie na filmach przyjmuje jawne założenie eksperymentalne: dekodowanie od `first_frame` do `last_frame` włącznie, z numeracją od zera. Granicę poza rzeczywiście zdekodowanym zakresem należy odrzucić. To nie jest potwierdzenie źródłowej numeracji ani synchronizacji; błędy względem referencji pozostają niedostępne do wyjaśnienia tej niejednoznaczności.

Źródło opisuje pierwotny pomiar ruchu w wirtualnych centymetrach. Zapisane współrzędne 3D obejmują w przybliżeniu zakres od -0,8 do 1,8, a wysokość głowy wynosi około 1,5, co sugeruje nieudokumentowaną konwersję przed eksportem. Bez dodatkowych dowodów nie wolno oznaczać tablic jako centymetrów ani metrów. Kolejność stawów sugeruje pionową oś Y, lecz kierunki osi globalnych i skrętność układu pozostają niepotwierdzone.

Czwarty składnik 3D wynosi dokładnie jeden w obu sprawdzonych tablicach. Jest to zgodne ze współrzędnymi jednorodnymi, lecz źródło tego nie wyjaśnia. Należy zachować składnik i nie traktować go jako pewności estymacji. Niezależną od jednostki diagnostykę geometryczną można opracowywać osobno w natywnych współrzędnych przy jawnym założeniu, bez deklarowania metrycznej oceny względem referencji.

Nazwy `c17` i `c18` wskazują kamery, a drugi film zapisano pionowo. Dopasowanie projekcji pikselowej, w tym transpozycja Camera18, wymaga jeszcze sprawdzenia nakładki przed obliczaniem metryk referencyjnych 2D. Punkty projekcji poza obrazem pozostają obserwacjami; nie są po cichu przycinane ani uznawane za uszkodzone.

Audyt zwraca zatem `passed_with_warnings` i `reference_metrics_ready: false`. Brakujące pliki, zmienione bajty, niepoprawne tablice i anotacje poza zakresem są błędami; nierozstrzygnięta semantyka stanowi osobne ostrzeżenia. Testy regresyjne obejmują uszkodzenia, brak metadanych, niepoprawne wymiary, wartości nieskończone, granice klatek i ochronę katalogu źródłowego.

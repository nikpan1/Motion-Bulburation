# Dane początkowe

[English](../en/data.md)

## Zbiór danych

REHAB24-6 jest początkowym zbiorem do opracowania i sprawdzenia pipeline'u. Zawiera nagrania ćwiczeń, referencyjne pozycje stawów, granice powtórzeń i binarne etykiety poprawności. Obejmuje 10 osób wykonujących sześć rodzajów ćwiczeń. Warunki udostępnienia dopuszczają niekomercyjne badania akademickie lub organizacji non-profit i wymagają cytowania powiązanej publikacji. [Zbiór i warunki użycia](https://zenodo.org/records/13305826)

Próbka pochodzi z wydania v1, DOI `10.5281/zenodo.13305826`. Wpisy zbioru i powiązanej publikacji mają klucze `cernek2024rehabdata` i `cernek2025rehab` w [bibliografii](references.bib).

## Lokalna próbka

Wybrano dwa nagrania przysiadów, `PM_038` i `PM_043`, dotyczące osób 4 i 5. Łącznie obejmują 40 opisanych powtórzeń, z których 27 oznaczono jako poprawne, a 13 jako błędne. Oba widoki kamer i odpowiadające im pliki stawów 2D oraz 3D znajdują się w `data/rehab24-6/`. Lokalna próbka zajmuje około 133 MB.

- `videos/` zawiera wybrane oryginalne pliki MP4.
- `2d_joints/` i `3d_joints/` zawierają odpowiadające im trajektorie referencyjne.
- `Segmentation.csv` zawiera pełną tabelę adnotacji.
- `sample-segmentation.csv` wybiera adnotacje dwóch nagrań.
- `Segmentation.txt`, `joints_names.txt` i `marker_names.txt` opisują oryginalne pola i nazwy punktów.
- `manifest.json` zapisuje adresy źródeł, elementy archiwów, rozmiary i sumy SHA-256.

Pliki pobrano z oryginalnych archiwów przez żądania zakresów bajtów HTTP. Sprawdzono sumy CRC wyodrębnionych plików ZIP oraz sumy MD5 małych plików źródłowych podane przez wydawcę. Lokalne dane są wyłączone z Gita.

## Planowane wykorzystanie

Zaczniemy od obejrzenia powtórzeń, powiązania klatek z trajektoriami stawów i sprawdzenia komponentów estymacji oraz porównania ruchu. Przy doborze przypadków należy uwzględnić adnotacje `mocap_erroneous` i obecności dodatkowych osób. Wydawca definiuje granice powtórzeń dla nagrań 30 FPS.

Do nagrań i granic powtórzeń używamy plików `30fps.npy`. Próbka zawiera trajektorie w wersjach 30 FPS i 120 FPS. Sprawdzone tablice 30 FPS mają wymiary `(klatki, 26, 2)` dla 2D oraz `(klatki, 26, 4)` dla 3D. Przed napisaniem importera należy ustalić znaczenie czwartej wartości zapisanej w danych 3D.

Próbka jest punktem startowym do opracowania rozwiązania. [S2](development/s2-poc.md) przeznacza osobę 4 do opracowania metody, a osobę 5 do odłożonej oceny, ze wszystkimi widokami jednej osoby w tej samej części. S2 korzysta z gotowych modeli bez ich trenowania na tej próbce. Wybór wzorców i wykluczenia opisują [zasady samodzielnego wykonania](development/autonomous-execution.md). Referencyjne pozycje stawów mogą służyć do oceny rekonstrukcji. Uczenie lub ocena konkretnych wskazówek wymaga adnotacji proponowanej zmiany i jej uzasadnienia.

## Pobranie całości

Pełny zbiór zajmuje około 5,7 GB w archiwach. Do analizy wideo z referencyjnymi stawami można zacząć od `videos.zip` (około 2,7 GB) i `3d_joints.zip` (około 551 MB), a pozostałe pliki dodać według potrzeb. Pełne archiwa zapisujemy w `data/rehab24-6/archives/`. [Strona pobierania](https://zenodo.org/records/13305826)

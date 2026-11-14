# Dopasowanie czasowe

[English](../en/alignment.md)

S2.10 implementuje A0 w `alignment.py`. `resample_features(record, samples=101)` odwzorowuje przedział między pierwszym a ostatnim znacznikiem czasu na postęp od 0 do 1. `align_linear(query, reference, samples=101)` porównuje próbki o równym postępie. Różnice mają znak **próba minus wzorzec**, są wyrażone w stopniach, a cechy są dopasowywane po nazwie.

Każda próbka zachowuje czas źródłowy, ułamkową pozycję w oryginalnych klatkach, ograniczające ją indeksy klatek, indeksy wierszy źródłowych i wagę interpolacji. Wynik zawiera również oryginalne czasy, indeksy klatek, czas między skrajnymi znacznikami, tożsamość źródła i skrót rekordu cech. Ta długość jest rozpiętością znaczników czasu, a nie liczbą klatek podzieloną przez FPS.

Próbka trafiająca dokładnie w obserwację korzysta z jej oryginalnej wartości. Interpolacja wymaga dwóch poprawnych obserwacji w kolejnych oryginalnych klatkach. Nie jest prowadzona przez brakujące obserwacje ani indeksy klatek. Nieważne wartości pozostają `null` z przyczyną. Całkowicie niedostępna cecha opcjonalna, np. nachylenie tułowia, nie unieważnia użytecznych kolan. Mniej niż dwie klatki źródłowe, błędny rozmiar siatki lub brak wspólnie poprawnych obserwacji dają jawny błąd.

Funkcja `paired_differences(query_resampled, reference_resampled, pairs)` przyjmuje pary indeksów siatki i jest używana także przez ograniczone DTW. Diagnostyka obejmuje liczbę poprawnych par, pokrycie oraz kątowy RMSE. Opisują one różnicę względem wybranego nagrania, a nie poprawność ćwiczenia.

## Uruchomienie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-10 align-linear --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json
.venv/Scripts/python.exe -m pytest -q
```

Dla rzeczywistej pary zapisano `data/poc/runs/s2-10/alignment.json` ze 101 poprawnymi parami na kolano. RMSE lewego/prawego kolana wyniósł 16,809/18,143 stopnia. Rozpiętości czasu próby i wzorca pozostają równe 2,633/2,333 sekundy; nachylenie tułowia pozostaje niedostępne.

Przeszło wszystkich 80 testów. Obejmują one zerową różnicę przy dopasowaniu do siebie, kopię równomiernie trzykrotnie rozciągniętą w czasie, znak różnic, dopasowanie nazw cech, mapowanie granic i interpolacji, brakujące obserwacje i klatki, niewystarczające wejście oraz serializację.

## Ograniczone DTW

S2.11 dodaje `align_dtw(query, reference, samples=101, radius=10)` w `dtw.py`. Pasmo Sakoe-Chiba wymaga `abs(query_index - reference_index) <= radius`. Ścieżki łączą oba końce krokami `(1,1)`, `(1,0)` lub `(0,1)`. Przy równych skumulowanych kosztach preferowany jest poprzednik po przekątnej, następnie pionowy i poziomy, co zapewnia deterministyczność wyniku.

Koszt lokalny jest średnią kwadratów różnic obu cech zgięcia kolan. Zestaw pozostaje stały na całej ścieżce; opcjonalne wartości tułowia nie wchodzą do kosztu. API dopuszcza jawnie zapisany wybór jednego kolana, ale nigdy nie usuwa po cichu brakującej cechy kosztu. Co najmniej 80% obserwacji oryginalnych i po próbkowaniu musi zawierać wszystkie wybrane cechy. Ten wstępny próg nie gwarantuje istnienia ścieżki: pełne dopasowanie nie może przeskakiwać nieważnego wiersza źródłowego ani brakującej oryginalnej klatki, nawet gdy rzadsza siatka ukrywa lukę. Niewystarczające pokrycie i brak możliwej ścieżki zgłaszają `DtwFailure` z kodem i szczegółami. CLI zapisuje nieudany wynik bez ocen liczbowych i zwraca kod zakończenia 1.

Wynik zachowuje mapowania źródłowe i porównywane cechy takie jak A0, a także pary indeksów siatki, dopasowane pozycje i czasy oryginalnych klatek, parametry pasma, długość ścieżki, koszt i pokrycie. Wybór podstawowej metody pozostaje odłożony do S2.14; minimalizacja samej rozbieżności nie dowodzi lepszego dopasowania.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-11/radius-10 align-dtw --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json --radius 10
```

Tę samą parę z części rozwojowej uruchomiono z promieniami 5, 10 i 15. Wyniki znajdują się w `data/poc/runs/s2-11/radius-<radius>/alignment.json` oraz nadrzędnym `summary.json`.

| Dopasowanie | Pary ścieżki | Największe przesunięcie na siatce | RMSE lewego/prawego kolana, stopnie |
| --- | ---: | ---: | ---: |
| A0 liniowe | 101 | 0 | 16,809 / 18,143 |
| A1 promień 5 | 126 | 5 | 11,895 / 12,924 |
| A1 promień 10 | 136 | 10 | 8,904 / 9,728 |
| A1 promień 15 | 143 | 15 | 6,761 / 7,842 |

Każdy wynik DTW dochodzi do granicy pasma. Różnice pokazują wrażliwość na dopuszczone odkształcenie czasu, a nie dowód poprawy wskazówek. Przeszło wszystkich 95 testów, w tym identyczność, znane nieliniowe odkształcenie czasu, monotoniczne i ograniczone ścieżki, deterministyczne remisy, jawny wybór jednej cechy, niewystarczające pokrycie, brak ścieżki i luki źródłowe ukryte przez rzadszą siatkę.

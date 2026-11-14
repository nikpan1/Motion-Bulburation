# Dopasowanie czasowe

[English](../en/alignment.md)

S2.10 implementuje A0 w `alignment.py`. `resample_features(record, samples=101)` odwzorowuje przedział między pierwszym a ostatnim znacznikiem czasu na postęp od 0 do 1. `align_linear(query, reference, samples=101)` porównuje próbki o równym postępie. Różnice mają znak **próba minus wzorzec**, są wyrażone w stopniach, a cechy są dopasowywane po nazwie.

Każda próbka zachowuje czas źródłowy, ułamkową pozycję w oryginalnych klatkach, ograniczające ją indeksy klatek, indeksy wierszy źródłowych i wagę interpolacji. Wynik zawiera również oryginalne czasy, indeksy klatek, czas między skrajnymi znacznikami, tożsamość źródła i skrót rekordu cech. Ta długość jest rozpiętością znaczników czasu, a nie liczbą klatek podzieloną przez FPS.

Próbka trafiająca dokładnie w obserwację korzysta z jej oryginalnej wartości. Interpolacja wymaga dwóch poprawnych obserwacji w kolejnych oryginalnych klatkach. Nie jest prowadzona przez brakujące obserwacje ani indeksy klatek. Nieważne wartości pozostają `null` z przyczyną. Całkowicie niedostępna cecha opcjonalna, np. nachylenie tułowia, nie unieważnia użytecznych kolan. Mniej niż dwie klatki źródłowe, błędny rozmiar siatki lub brak wspólnie poprawnych obserwacji dają jawny błąd.

Funkcja `paired_differences(query_resampled, reference_resampled, pairs)` przyjmuje pary indeksów siatki i będzie używana także przez ograniczone DTW. Diagnostyka obejmuje liczbę poprawnych par, pokrycie oraz kątowy RMSE. Opisują one różnicę względem wybranego nagrania, a nie poprawność ćwiczenia.

## Uruchomienie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-10 align-linear --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json
.venv/Scripts/python.exe -m pytest -q
```

Dla rzeczywistej pary zapisano `data/poc/runs/s2-10/alignment.json` ze 101 poprawnymi parami na kolano. RMSE lewego/prawego kolana wyniósł 16,809/18,143 stopnia. Rozpiętości czasu próby i wzorca pozostają równe 2,633/2,333 sekundy; nachylenie tułowia pozostaje niedostępne.

Przeszło wszystkich 80 testów. Obejmują one zerową różnicę przy dopasowaniu do siebie, kopię równomiernie trzykrotnie rozciągniętą w czasie, znak różnic, dopasowanie nazw cech, mapowanie granic i interpolacji, brakujące obserwacje i klatki, niewystarczające wejście oraz serializację.

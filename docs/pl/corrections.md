# Kandydaci korekt względem wzorca

[English](../en/corrections.md)

S2.15 implementuje jedną deterministyczną regułę w `corrections.py`: `knee-deepest-reference-deviation-1`. `generate_candidates(query, reference, alignment, protocol, tolerance_deg=...)` działa identycznie dla rekordów cech B0 i B1. Sprawdza skróty oryginalnych cech zapisane w wybranym dopasowaniu oraz utrwalony protokół, gdy dopasowanie pochodzi z kontrolowanego porównania.

## Faza i dowody

Każda użyteczna strona wymaga co najmniej 80% poprawnych obserwacji w obu rekordach. Środkiem fazy jest pierwsza oryginalna klatka próby o maksymalnym średnim zgięciu kwalifikujących się kolan. Jeśli kwalifikuje się tylko jedna strona, faza jawnie zapisuje ten wariant zastępczy. Wyśrodkowane okno musi zawierać dokładnie pięć kolejnych, poprawnych **oryginalnych klatek**. Szczyt przy granicy lub z nieważnym oknem powoduje wstrzymanie wyniku, zamiast przesunięcia do wygodniejszej fazy.

Dla każdej z pięciu klatek reguła znajduje ułamkową pozycję na siatce próby. Wyznacza medianę dopasowanych indeksów siatki wzorca przy obu granicach i interpoluje to monotoniczne przyporządkowanie. Następnie próbkuje oryginalną cechę wzorca bezpośrednio w otrzymanym czasie. Zachowuje każdą klatkę/wartość próby, zbiory dopasowań siatki, mediany, wagi interpolacji, granice klatek wzorca i jego oryginalne wartości. Nieważne próbki wzorca, brakujące klatki lub nieważny przedział źródłowy między rzadkimi dopasowanymi próbkami wstrzymują wynik danej strony.

`observed_deg` i `reference_deg` są średnimi arytmetycznymi pięciu wartości. Zmiana ze znakiem to **wzorzec minus próba**. Kandydat powstaje tylko wtedy, gdy jej wartość bezwzględna przekracza wybraną tolerancję powiększoną o numeryczny epsilon `1e-9` stopnia. Wartość dodatnia oznacza `increase_flexion`, a ujemna `decrease_flexion`. Utrwalona podstawowa tolerancja to 10 stopni, z analizą wrażliwości 5/10/15. Ranking porządkuje kandydatów według bezwzględnej różnicy, a przy remisie najpierw stronę lewą.

Rekord zachowuje również `center_observed_deg` i `center_reference_deg`: walidacja modelem nie może mylić średniej pięciu klatek z geometrią środkowej klatki. Kandydaci zawierają regułę, stronę, fazę, wielkość zmiany, skróty źródeł/dowodów i deterministyczny identyfikator. Przypadki mieszczące się w tolerancji oraz niewiarygodne zwracają jawne przyczyny. Ten krok nie implementuje walidacji B2.

Są to odchylenia od jednego wybranego nagrania. Nie potwierdzają, że ćwiczenie jest niepoprawne ani że proponowana zmiana jest właściwa.

## Uruchomienie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-15/B1/tolerance-10 generate-candidates --query-features data/poc/runs/s2-14/B1-query-features.json --reference-features data/poc/runs/s2-14/B1-reference-features.json --alignment data/poc/runs/s2-14/B1-linear.json --tolerance 10
```

Rzeczywista para rozwojowa dała dwóch kandydatów w każdym przebiegu B0/B1 dla wszystkich trzech tolerancji. Oba warianty wybrały oryginalne klatki próby od 240 do 244, ze środkiem w klatce 242. Wyniki znajdują się w `data/poc/runs/s2-15/<variant>/tolerance-<value>/candidates.json`; `summary.json` zawiera wszystkie sześć przebiegów.

| Wariant | Średnia zmiana lewego kolana, stopnie | Średnia zmiana prawego kolana, stopnie | Kierunek |
| --- | ---: | ---: | --- |
| B0 | -22,891 | -29,529 | Zmniejszenie zgięcia |
| B1 | -23,360 | -27,514 | Zmniejszenie zgięcia |

Na lokalnym hoście przeszło wszystkich 138 testów, w tym dodatnie/ujemne różnice, granica tolerancji, arytmetyka dowodów oryginalnych klatek, luki i nieważna najgłębsza faza, jawny wariant jednostronny, kontrola przedziałów między rzadkimi próbkami wzorca, przyporządkowanie DTW, ranking oraz odrzucanie niezgodnego źródła.

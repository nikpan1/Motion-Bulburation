# Wspólne cechy ruchu

[English](../en/features.md)

S2.9 implementuje `features.py`. `extract_features(MovementRecord)` zwraca `FeatureRecord` z wartościami `[klatki, cechy]`, maskami poprawności, przyczynami braku wyniku, oryginalnymi indeksami klatek i czasem, tożsamością źródła oraz skrótem semantycznym rekordu źródłowego. JSON zapisuje brakujące wartości jako `null`; `save`, `load`, `to_dict`, `from_dict` i `feature_index` umożliwiają wykorzystanie danych w kolejnych krokach dopasowania czasowego.

## Definicje i ograniczenia

- `left_knee_flexion` i `right_knee_flexion`: 180 stopni minus kąt wewnętrzny biodro-kolano-kostka, obliczany z kanonicznych stawów 3D. Wyprostowana konfiguracja daje 0 stopni, a kąt prosty 90 stopni. Te geometryczne kąty bez znaku nie odróżniają przeprostu i nie są natywnymi współrzędnymi anatomicznymi modelu.
- `trunk_inclination`: kąt między wektorem od środka bioder do środka barków a jawnie zweryfikowaną osią skierowaną w górę. Metadane ruchu `up_axis: {"vector": [0, 1, 0], "verified": true, "source": "dowód weryfikacji"}` należy podawać tylko po ustaleniu tej osi we współrzędnych rekordu. Natywne wyniki MediaPipe nie mają obecnie zweryfikowanej osi pionowej, dlatego nachylenie tułowia nie jest wyznaczane.
- Nieważne obserwacje, brakujące stawy, odcinki o zerowej długości i niezweryfikowana oś pionowa mają osobne przyczyny. Ten krok nie wygładza danych, nie interpoluje przez braki ani nie ocenia poprawności wykonania na podstawie progów. Rzuty obrazu są odrzucane jako wejście do tych cech 3D.
- Przesunięcie i jednolita zmiana skali nie zmieniają cech kątowych. Natywne współrzędne referencyjne pozostają danymi diagnostycznymi z zachowanymi metadanymi niepewności; obliczenie kąta nie potwierdza synchronizacji, mapowania anatomicznego ani jednostek metrycznych.

## Uruchomienie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-9/PM_038-r002-c17 extract-features --movement data/poc/pose/2e83ccca9c195dc6db176bb7cc1979786cdfa5a65bf446a340d03f168d23c20c/world.json
.venv/Scripts/python.exe -m pytest -q
```

Zapisana w pamięci podręcznej próba `PM_038-r002-c17` dała 80 poprawnych obserwacji na kolano, a wzorzec `PM_038-r001-c17` 71. Wszystkie obserwacje nachylenia tułowia są wstrzymane z przyczyną `up_axis_unverified`. Wyniki znajdują się w `data/poc/runs/s2-9/<case>/features.json` oraz `summary.json` w katalogu nadrzędnym. Nie wykonywano nowej inferencji.

Przeszło wszystkich 67 testów, w tym znane kąty, niezmienność przy przesunięciu i zmianie skali, nieważne obserwacje i odcinki o zerowej długości, brakujące stawy, zachowanie zweryfikowanej osi, serializacja, błędne rekordy oraz ochrona przed nadpisaniem źródła. Testy weryfikują obliczanie cech, a nie poprawność ćwiczenia lub proponowanej korekty.

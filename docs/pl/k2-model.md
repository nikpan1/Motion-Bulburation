# Drugi istniejący model: K2

[English](../en/k2-model.md)

S2.23 importuje i oblicza oficjalny `RajagopalLaiUhlrich2023.osim` przez ten sam natywny adapter OpenSim 4.6 co [K1](opensim-model.md). Weryfikuje to kinematykę prostą niezależnie od dopasowania do wideo. Dopasowanie K2 i kalibracja osoby wyłącznie z wejścia należą do S2.25; istniejące modele osób K1 i pamięć podręczna pozostają niezmienione.

## Zasób i uruchomienie

[Oficjalny zasób](https://github.com/opensim-org/opensim-models/blob/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Rajagopal/RajagopalLaiUhlrich2023.osim) przypięto do rewizji `d9b05d470b1a481c222372c85b75772faf8f7792`, 922865 bajtów, SHA-256 `8f30d0b64750b87eb7f705907862590535212b4afd7e919faa3fd7d1683d22ec`. `ensure_model(path, "K2")` stosuje 60-sekundowy limit oczekiwania sieciowego, limit danych 2 MiB i obowiązkową kontrolę skrótu. Uszkodzony zapisany zasób jest odrzucany, a nie nadpisywany. Licencja zasobu pozostaje niezweryfikowana jak dla K1; pobrany model nie jest redystrybuowany.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-23 model-smoke --body-model-id K2
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-23/extended model-forward --body-model-id K2 --coordinates configs/k2-forward.json
```

`--body-model` opcjonalnie zmienia ścieżkę, ale nie wybraną tożsamość ani oczekiwany skrót. Wywołania w Pythonie używają `ensure_model`, a następnie przekazują skrót i metadane zasobu do `OpenSimModel`. `export_model_smoke` i `export_forward` przyjmują argument nazwany `model_id="K2"`; domyślny pozostaje K1. `compare_inventories` raportuje dokładne różnice pól zinwentaryzowanych wielkości.

## Zmierzone różnice względem K1

Oba modele udostępniają 22 bryły, 39 współrzędnych, dwa wymuszane liniowe sprzężenia rzepki i te same osiem ścieżek układów obserwacji. Nazwy i masy brył, nazwy/typy/jednostki/wartości domyślne/blokady/ograniczanie współrzędnych oraz definicje sprzężeń są zgodne. Różni się dziesięć zakresów współrzędnych, symetrycznie po lewej i prawej stronie:

| Współrzędna natywna | Zakres K1, radiany | Zakres K2, radiany |
| --- | --- | --- |
| `knee_angle` | 0 do 2.0944 | 0 do 2.44346095279206 |
| `ankle_angle` | -0.6981317 do 0.52359878 | -0.8726646259971648 do 0.8726646259971648 |
| `subtalar_angle` | -0.34906585 do 0.34906585 | -0.610865238198015 do 0.610865238198015 |
| `mtp_angle` | -0.52359878 do 0.52359878 | -0.7853981633974483 do 0.52359878 |
| `pro_sup` | 0 do 1.57079633 | 0 do 2.09 |

Pozycja obserwacji kolana w układzie kości udowej zmienia się z `[-0.00809, -0.40796, ±0.00275]` m na `[-0.0045, -0.4096, ±0.00175]` m, z dodatnim z po lewej. Pozostałe mocowania obserwacji są zgodne. Adapter odczytuje natywne przesunięcia zamiast kopiować geometrię K1. Przy identycznych konfiguracjach neutralnej i zgiętej największa różnica obserwacji wyniosła 0,006961 m. Porównanie inwentarzy nie stwierdza zgodności właściwości mięśni, sił ani bezwładności.

Natywne współrzędne kolana 0 i 1 rad dały wspólne geometryczne zgięcia kolana 0,578835 i 56,834562 stopnia, względem 1,048983 i 56,849378 stopnia w K1. Współrzędne natywne muszą zatem pozostać odróżnione od cech geometrycznych. Dodatkowa konfiguracja kolana 2,3 rad mieści się w zakresie K2, ale jest odrzucana przez K1. Nie można wymuszać identycznych zakresów i przesunięć punktów w późniejszych porównaniach.

## Sprawdzenia i ograniczenia

Oba zasoby wykonują te same testy importu, punktów obserwacji, geometrii neutralnej/zgiętej, sztywnej geometrii lokalnej z natywnymi translacjami kolana, wymuszania zakresów, blokad, sprzężeń, odrzucania błędnych wejść i powtarzalności. Bezpośrednie przypisanie `knee_angle_l_beta`/`knee_angle_r_beta` pozostaje nieobsługiwane. Zmiany zablokowanych obustronnych współrzędnych stawu podskokowego, MTP, zgięcia i odchylenia nadgarstka są odrzucane. Szersze zapisane zakresy nie odblokowują tych współrzędnych. Zachowanie zakresów i obcinania nadal zależy od natywnego wymuszania ograniczeń, dlatego adapter jawnie waliduje żądania.

Artefakty w `data/poc/runs/s2-23/` obejmują `inventory.json`, `forward.json`, `features.json`, `constraints.json`, `summary.json`, `k1-k2-comparison.json` i `extended/forward.json`. Zapisują rzeczywisty skrót K2 i konfiguracje natywne. Testy adaptera przeszły dla obu modeli. Eksperyment nie potwierdza jakości rekonstrukcji wideo, fizycznej kalibracji grawitacji, kontaktu, równowagi ani bezpieczeństwa korekt.

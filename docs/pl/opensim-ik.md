# Skalowanie z danych wejściowych i natywna kinematyka odwrotna

[English](../en/opensim-ik.md)

S2.13 dopasowuje [istniejący model K1](opensim-model.md) natywnym `InverseKinematicsSolver` z OpenSim, wykorzystując osiem jednakowo ważonych punktów obserwacji i dokładne więzy sprzęgające. Nie zastępuje modelu własnym szkieletem. Solver minimalizuje rozbieżności punktów zgodnie z opisem [oficjalnego API](https://opensim-org.github.io/opensim-moco-site/docs/1.1.0/html_user/classOpenSim_1_1InverseKinematicsSolver.html).

## Utrwalony model osoby i zasady dopasowania

Dla osoby 4 kalibracja używa wyłącznie estymacji P1 z filmu `PM_038-r001-c17`, klatek od 130 do 144. Mediana obustronnych stosunków długości biodro-kolano względem neutralnego K1 daje jednolitą skalę **0,9780066301**. OpenSim stosuje ją raz do wszystkich brył. Końcowy R1 znajduje się w `data/poc/person-models/p4-k1-native/` i zawiera `scaled.osim` oraz `person.json`; wzorzec i próba korzystają z tego samego pliku. SHA-256 modelu to `b1db9c145775813ee848564afe820404244ecd6c1cf42401077b0248f424d898`. Metadane utrwalają sumy danych kalibracji, klatki, stosunki skali, wagi punktów, blokady współrzędnych i ustawienia solvera. Inna kalibracja nie może go niejawnie zastąpić. Wcześniejszy katalog `p4-k1/` jest nieaktualnym lokalnym szkicem.

14 swobodnych współrzędnych obejmuje przesunięcia miednicy, jej przechylenie boczne i obrót, obustronne zgięcie/przywiedzenie bioder i zgięcie kolan oraz trzy współrzędne odcinka lędźwiowego. Pochylenie miednicy, osiowe obroty bioder i nieobserwowane współrzędne dystalne/rąk pozostają zablokowane na jawnych wartościach domyślnych modelu. Dwie zależne współrzędne rzepki pozostają sprzężone. Blokady są założeniami dla rzadkich obserwacji, a nie estymacją anatomii osoby. Odtworzenie syntetyczne i numeryczny jakobian obserwacji potwierdzają lokalną identyfikowalność tylko w badanej zgiętej pozycji.

Każde powtórzenie używa jednej stałej orientacji ortonormalnej wyznaczonej z median kierunków bioder i tułowia w pierwszych 15 kolejnych, w pełni ważnych klatkach. Centrowanie bioder w każdej klatce usuwa przesunięcie. Orientacja z wejścia pozwala obsłużyć różne kamery bez zmiany skali R1, ale nie ustala fizycznego pionu. Transformacja i centrowanie są zapisywane. Wspólne kąty kolan są niezmiennicze względem tej sztywnej transformacji; pochylenie tułowia pozostaje niedostępne w rekonstrukcji filmu.

W dopasowywanej klatce wszystkie osiem obserwacji musi być ważnych; przypadek wymaga co najmniej 80% takich klatek i poprawnego okna orientacji. Każda klatka zaczyna od domyślnego stanu modelu i wywołuje natywne `assemble`, z dokładnością `1e-6`, równymi wagami punktów i bez regularyzacji czasowej. Błąd solvera, niespełnione ograniczenie modelu lub RMS odległości punktów powyżej eksperymentalnego progu **0,10 m** wstrzymuje pozycje zrekonstruowane dla klatki. Próg jest ustawieniem integracyjnym w jednostkach estymacji, a nie standardem anatomicznym lub klinicznym. Natywne współrzędne, reszty i przyczyny niepowodzenia pozostają oddzielone od wspólnych cech geometrycznych.

## Weryfikacja

| Sprawdzenie | Zaobserwowany wynik |
| --- | --- |
| Odtworzenie współrzędnych syntetycznych | Maksymalny błąd `1,22e-5` rad/m, poniżej zadanej tolerancji `1e-3`. |
| Syntetyczny RMS odległości punktów | `1,37e-6 m`, poniżej zadanej tolerancji `1e-4 m`. |
| Jakobian w badanej pozycji syntetycznej | Rząd 14/14; bez twierdzenia o globalnej identyfikowalności ani o każdej klatce. |
| Wzorzec `PM_038-r001-c17` | 71/71 przyjętych klatek, 2,99 s czasu solvera, RMS odległości punktów 0,031408 m. |
| Próba `PM_038-r002-c17` | 80/80 przyjętych klatek, 3,68 s czasu solvera, RMS odległości punktów 0,031439 m. |
| Stały model | Te same sumy R1/modelu; geometria lokalnych punktów brył niezmieniona przed i po dopasowaniu. |
| Natywne przesunięcia stawu | Odległość biodro-kolano pozostaje około 0,399075 m; kolano-kostka zmienia się o kilka milimetrów wraz z przesunięciem w oryginalnym modelu kolana. |
| Powtórne uruchomienie | Oba końcowe wyniki wykorzystały sprawdzoną pamięć podręczną. |

Reszty porównują punkty modelu z estymowanymi punktami obrazu, a nie z prawdą referencyjną motion capture. Jednolite skalowanie zachowuje ogólne proporcje i nie potwierdza skali monocularnej. Podczas skalowania OpenSim zmienił masę modelu z 75,337 na 70,4748 kg; wartości zapisano, nie są używane do dynamiki i nie są pomiarami osoby. Nie użyto trajektorii referencyjnych 3D ani obserwacji z części odłożonej.

`data/poc/runs/s2-13/summary.json` wskazuje końcowy R1 i obie końcowe pamięci podręczne; `synthetic-recovery.json` zapisuje odtworzenie i dowód rzędu. Katalogi dopasowań w `data/poc/fits/` zawierają `reconstruction.json`, `features.json`, `diagnostics.json` i metadane cache z sumami kontrolnymi. Wszystkie **117 testów przeszło**, w tym wstrzymywanie brakujących/niedopasowanych obserwacji, utrwalenie skali, zmienione zasoby, ograniczenia źródeł, niezmienniczość kątów i odtwarzanie uszkodzonych metadanych cache.

## Polecenia i API

```powershell
$reference = .venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose estimate-pose --case PM_038-r001-c17 | ConvertFrom-Json
$query = .venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose estimate-pose --case PM_038-r002-c17 | ConvertFrom-Json
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/person-models/p4-k1-native create-person-model --movement $reference.world_record --person-id 4
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/fits fit-ik --movement $reference.world_record --person-model data/poc/person-models/p4-k1-native
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/fits fit-ik --movement $query.world_record --person-model data/poc/person-models/p4-k1-native
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-13 ik-recovery
```

`create_person_model(record, model_path, directory, person_id)` utrwala R1. `load_person_model(directory)` go sprawdza. `fit_record(record, directory)` zwraca rekonstrukcję `MovementRecord` i diagnostykę. `export_fit(movement_path, directory, output)` dodaje sprawdzoną pamięć podręczną i eksport wspólnych cech. Tożsamość osoby z wejścia musi zgadzać się z R1; trajektorie referencyjne i nierozstrzygnięte jednostki nie mogą stać się źródłem podstawowej kalibracji.

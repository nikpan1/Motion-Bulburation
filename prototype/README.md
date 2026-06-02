# Prototyp korekty sekwencji pozy 3D

**Eksperymenty M2/M3:** [audyt, strojenie DEV i zamrożona ewaluacja](experiments/README.md). Uruchomienie: `..\.venv\Scripts\python.exe -m experiments demo --out outputs/my-research` z katalogu `prototype`.

**Interfejs wideo:** [Motion Compare](video_poc/README.md) pozwala wgrać nagranie oceniane i wzorcowe, uzyskać szkielety, porównanie oraz feedback opisowy. Uruchomienie: `..\.venv-video\Scripts\python.exe -m video_poc.app` z katalogu `prototype`.

**Rozszerzenie:** [uczony moduł oceny ruchu i feedbacku](assessment/README.md) zawiera osobną demonstrację, trening pojęć, kalibrację oraz raporty tekstowe. Nie zmienia działania korektora.

Działający eksperyment w Pythonie oparty na [protokole M1](../Resources/M1-protocol.md), [podsumowaniu researchu](../Resources/M1-summary.md) i zakresie z [abstract.md](../abstract.md). Realizuje przetwarzanie **od gotowej sekwencji H36M17 do korekty, niepewności i raportu**. Nie zawiera jeszcze estymacji pozy z filmu przez AlphaPose/MotionBERT ani danych Fit3D.

## Uruchomienie

W PowerShell, z katalogu głównego projektu, przy istniejącym środowisku `.venv`:

```powershell
cd prototype
..\.venv\Scripts\python.exe -m poseproto demo --out outputs/my-demo --animate
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Wybierz nowy katalog wyjściowy przy kolejnym uruchomieniu. Program odmawia nadpisania istniejących wyników. Do odtworzenia środowiska od zera (sprawdzone na Pythonie 3.12):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r prototype/requirements-lock.txt
```

Sprawdzony lokalnie wynik: [raport demonstracji](outputs/demo-verified/results/report.md), [animacja](outputs/demo-verified/results/synthetic_test_1_squat/stickman.gif). Wyniki oraz środowisko są ignorowane przez `.gitignore` i trzeba je wygenerować po skopiowaniu samego kodu.

## Co robi program

1. Waliduje szkielet, znaczniki czasu, confidence i metadane. Wspólnie dla wszystkich metod interpoluje krótkie, obustronnie ograniczone luki do 0,1 s; zachowuje oryginalne wejście i maskę interpolacji.
2. Porównuje `raw` po wspólnym przygotowaniu, filtr Savitzky–Golay, korektę `fixed` i korektę `adaptive`.
3. Korektor minimalizuje ważone odchylenie od obserwacji, zmienność długości kości i przyspieszenie. Działa względem miednicy, po normalizacji długością podudzia; przywraca oryginalną translację miednicy. Długości kości estymuje z obserwacji, bez referencji i bez wzorca idealnego przysiadu.
4. Dopasowuje monotoniczne odwzorowanie confidence na błąd kwadratowy na `cal_weight`. Odwrotność tego błędu daje wagi adaptacyjne. Na innych osobach (`cal_output`) wyznacza empiryczne przedziały błędu kąta kolana.
5. Z referencją oblicza SN-MPJPE nóg, błędy kątów, ROM, ekstremów, czasu i asymetrii, pokrycie przedziałów oraz risk–coverage. Wyniki agreguje najpierw po sekwencjach osoby, potem po osobach. Bez referencji zapisuje predykcje i diagnostykę bez metryk dokładności.
6. Wyłącza i zmniejsza o połowę każdy z dwóch rodzajów więzów; zapisuje zmiany wyniku i kontrolne powtórzenie solvera. To pomiar wrażliwości rozwiązania, a nie dowód fizycznej poprawności.

Referencja jest używana przy kalibracji i ocenie, nigdy przez ścieżkę korekcji. Program blokuje nakładanie się uczestników kalibracji i testu oraz użycie kalibracji syntetycznej na danych oznaczonych jako rzeczywiste.

## Dane wejściowe

Format NPZ bez pickle:

| Pole | Znaczenie |
|---|---|
| `positions` | float `(T,17,3)`, NaN oznacza brak obserwacji |
| `confidence` | float `(T,17)` w `[0,1]`, po dopasowaniu do tych samych stawów i klatek |
| `timestamps` | float `(T,)` w sekundach, rosnące, równomierne próbkowanie |
| `metadata_json` | pojedynczy napis JSON według przykładu poniżej |
| `reference` | opcjonalne float `(T,17,3)`, te same stawy, klatki i osie; wymagane do kalibracji |

Przykładowe metadane, które należy uzupełnić zgodnie z rzeczywistym eksportem:

```json
{
  "subject_id": "person_001",
  "sequence_id": "squat_001",
  "split": "inference",
  "unit": "arbitrary",
  "coordinate_system": "camera_x_right_y_down_z_forward",
  "skeleton": "h36m17",
  "synthetic": false,
  "joint_names": ["pelvis", "right_hip", "right_knee", "right_ankle", "left_hip", "left_knee", "left_ankle", "spine", "thorax", "nose", "head", "left_shoulder", "left_elbow", "left_wrist", "right_shoulder", "right_elbow", "right_wrist"]
}
```

`unit` może być `m`, `mm` lub `arbitrary`. Konwencja osi w przykładzie nie jest automatycznie wykrywana ani konwertowana. Animacja zakłada oś Y skierowaną w górę jak w generatorze; dla innej konwencji trzeba dostosować wizualizację. Do oceny powtórzeń dodaj `"repetitions": [[0,90],[90,180]]` — przedziały indeksów `[początek,koniec)`, ustalone dla własnej sekwencji.

Importer pakuje przygotowane tablice NPY:

```powershell
..\.venv\Scripts\python.exe -m poseproto import-motionbert --positions positions.npy --confidence confidence.npy --timestamps timestamps.npy --metadata metadata.json --out data/squat_001.npz
```

Nazwa importera oznacza docelowy format szkieletu; **nie uruchamia MotionBERT, nie mapuje Halpe26 i nie odtwarza confidence ani synchronizacji**. Nie wolno podać 26-stawowego confidence bez jawnej konwersji. Przed importem trzeba zweryfikować osie, kolejność stawów i dopasowanie czasowe. Dla referencji dodaj `--reference reference.npy`.

## Kalibracja i własne sekwencje

Zbiory muszą mieć rozłączne `subject_id`. Pliki kalibracyjne wymagają referencji i `split` odpowiednio `cal_weight` oraz `cal_output`; wejście do `run` ma `test` lub `inference`.

```powershell
..\.venv\Scripts\python.exe -m poseproto calibrate --cal-weight data/cal_w.npz --cal-output data/cal_o.npz --out outputs/calibration-real.json
..\.venv\Scripts\python.exe -m poseproto run --input data/squat_001.npz --calibration outputs/calibration-real.json --out outputs/real-run --explain --animate
```

Oba argumenty kalibracji i `--input` przyjmują wiele plików. Wszystkie dane danej kalibracji powinny pochodzić z tej samej domeny, estymatora i spójnej konwencji; nie mieszaj danych syntetycznych z rzeczywistymi. Domyślne parametry są ustawieniami demonstracji, nie wynikiem strojenia na DEV. W eksperymencie należy wybrać je na osobnym DEV i przekazać przez `calibrate --config config.json`, bez strojenia na teście. Pola konfiguracji opisuje `Config` w `poseproto/correction.py`.

## Wyniki i ograniczenia

Katalog wynikowy zawiera `report.md`, `metrics.csv`, `summary.json`, zamrożoną `calibration.json` i `manifest.json` z konfiguracją, wersjami oraz hashami kodu i danych. Każda sekwencja ma `poses.npz`, `intervals.npz`, diagnostykę i wykres. Opcje dodają interwencje oraz animację pierwszej sekwencji.

- Demo generuje cztery różne syntetyczne osoby: po jednej do dwóch etapów kalibracji i dwie do testu. Zaszumienie celowo zależy od confidence. Korzystny wynik adaptacji nie stanowi dowodu skuteczności na rzeczywistym wideo.
- Korekcja wymaga kompletnego szkieletu w danym odcinku. Długie luki, także nadgarstka, wyłączają korekcję całej klatki. Nieudana optymalizacja zwraca przygotowane wejście i zapisuje fallback. Braki nie są usuwane z osi czasu.
- Wygładzanie i optymalizacja są offline. Nie ma modelu kontaktu stóp, ograniczeń klinicznych ani rozpoznawania poprawności ćwiczenia.
- Przedziały są empiryczne; nie ma gwarancji conformal, niezależności klatek ani walidacji przy zmianie domeny. Kalibracja zbiera próbki klatkowe, więc dłuższe nagrania mają większy wpływ. Risk–coverage wykorzystuje bazowy ranking confidence, nie wyuczony model błędu po korekcie.
- Geometryczny kąt kolana nie jest pełnym kątem anatomicznym. SN-MPJPE jest bezwymiarowe; program nie uzasadnia raportowania dokładności monokularnej w milimetrach.
- Prototyp nie zamyka M1 ani dalszych kamieni milowych. Pozostają dostęp do Fit3D, audyt próbki, rzeczywiste podziały osób, integracja RGB, walidacja na danych i uzgodnienie protokołu z promotorem.

## Struktura kodu

`data.py` — kontrakt i przygotowanie; `synthetic.py` — generator; `correction.py` — filtr i solver z gradientem; `uncertainty.py` — kalibracja; `evaluation.py` — metryki; `pipeline.py` — warianty i interwencje; `report.py` — raporty i grafika; `__main__.py` — CLI.

11 testów obejmuje gradient względem różnic skończonych, geometrię kątów, niezmienniczość metryk, brak przecieku referencji i uczestników, obsługę luk, niezbieżność solvera, kalibrację monotoniczną oraz zapis/odczyt danych.

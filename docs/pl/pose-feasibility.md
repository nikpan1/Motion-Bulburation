# Wykonalność lokalnej estymacji pozy P1

[English](../en/pose-feasibility.md)

## Sprawdzona implementacja

2026-11-14 oficjalny MediaPipe Pose Landmarker Full uruchomił się lokalnie w Windows z CPythonem 3.11.15 i wykonaniem na CPU. `uv.lock` przypina MediaPipe 1.2.3, OpenCV contrib 5.0.0.93 i NumPy 2.4.6. Instalujemy tylko dystrybucję contrib OpenCV, ponieważ również udostępnia `cv2`. Sprawdzenie nie wymagało GPU ani usługi chmurowej. Po [przygotowaniu środowiska](runtime.md) uruchom:

```powershell
.venv/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-2 pose-smoke --start-frame 130 --frame-count 10
```

Domyślnym wejściem jest nagranie osoby 4 z części do opracowania metody: `data/rehab24-6/videos/Ex6/PM_038-Camera17-30fps.mp4`. `--video` wybiera inne nagranie. Implementacja w `src/motion_bulbulation/pose_smoke.py` korzysta z [oficjalnego API Pythona](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python): tryb VIDEO, jedna poza, rosnące znaczniki czasu w milisekundach, progi detekcji/obecności/śledzenia 0,5, bez maski segmentacji.

## Wagi i warunki użycia

Polecenie pobiera [oficjalny pakiet Full float16 w wersji 1](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task), jeśli go brakuje, po czym sprawdza SHA-256. Istniejący plik z inną sumą kontrolną jest odrzucany bez zastępowania.

- Ścieżka lokalna: `data/poc/models/pose_landmarker_full.task`.
- Rozmiar: 9 398 198 bajtów.
- SHA-256: `5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1`.
- Oprogramowanie MediaPipe jest udostępniane na [licencji Apache 2.0](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE). Licencji treści dokumentacji nie traktujemy jako licencji wag. Nie zweryfikowano osobnej deklaracji licencji wewnątrz pobranych wag; pobieramy je z oficjalnej dystrybucji do lokalnego eksperymentu wykonalności i nie zapisujemy w Git ani nie redystrybuujemy. Kontekst modelu opisuje oficjalna [karta BlazePose GHUM](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf); próba jej pobrania podczas sprawdzenia przekroczyła limit czasu.
- Próbka wejściowa zachowuje warunki użycia zapisane w [dokumentacji danych](data.md).

## Wynik i ograniczenia

Przebieg zapisał `data/poc/runs/s2-2/native-pose.json` i `preview.jpg`. Wszystkie 10 klatek o zdekodowanych indeksach od 130 do 139 zwróciło jedną pozę z 33 punktami obrazu i 33 punktami world. Każdy punkt zachowuje nazwę, x/y/z, visibility i presence. JSON zawiera również sumy kontrolne nagrania i modelu, wersje oprogramowania, znaczniki czasu, opcje oraz czas inferencji każdej klatki. Sprawdzono podgląd: szkielet odpowiada jednej widocznej osobie.

Inicjalizacja trwała 0,095 s; dziesięć wywołań inferencji łącznie 0,147 s, czyli około 14,7 ms na klatkę. Ten mały test na CPU nie uwzględnia dekodowania, renderowania, obliczania sum kontrolnych ani zapisu w czasie inferencji i nie jest benchmarkiem przepustowości.

Współrzędne x/y obrazu są znormalizowane, a z oznacza estymowaną względną głębokość. Współrzędne world są estymowane w metrach z początkiem w połowie odległości między biodrami, w natywnym układzie MediaPipe. Są kandydatem na wejście 3D kolejnych eksperymentów, bez potwierdzenia dokładności metrycznej, zgodności z układem laboratorium ani osi grawitacji. Wynik jest estymacją, a nie referencją motion capture. Kolejność 33 nazw odpowiada MediaPipe: punkty twarzy, barki, łokcie, nadgarstki i punkty dłoni, biodra, kolana, kostki, pięty i punkty stóp.

Przed S2.8 wspólny rekord ruchu musi określić mapowanie oraz obsługę braków i pewności. Przed dopasowaniem biomechanicznym trzeba jawnie ustalić osie ciała, skalę i odpowiedniość obserwacji. Ten przebieg stosuje indeksy zdekodowanych klatek od zera; konwencję indeksowania adnotacji pozostawia S2.3. Osiem ukierunkowanych testów przeszło przez `.venv/Scripts/python.exe -m pytest -q`, w tym odrzucenie zmienionych wag i błędnego zakresu klatek. Dodatkowo sprawdzono rzeczywisty wynik: po 33 punkty w obu reprezentacjach współrzędnych i ściśle rosnące znaczniki czasu.

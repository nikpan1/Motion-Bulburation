# Motion Compare — lokalny interfejs Python

Dwa filmy → rzeczywista estymacja szkieletu MediaPipe → dopasowanie przebiegu → pomiary → opis różnic z przedziałami czasu. Interfejs Gradio jest dostępny w przeglądarce, backend działa lokalnie w Pythonie na CPU.

## Najnowsze wyniki M2–M4

Domyślna zakładka **Laboratorium M2–M4** automatycznie wczytuje najnowszy ukończony eksperyment z `prototype/outputs`. Możesz:

- wybrać przebieg i sekwencję, rozwinąć tabelę czterech metod;
- przesuwać klatkę i porównywać szkielet raw z smoothing, fixed lub adaptive;
- obejrzeć zapisane wykresy kątów, referencji, przedziałów niepewności i wielkości korekt;
- filtrować fragmenty wyjaśnień według stawu i statusu (`supported`, `ambiguous`, `unverifiable`, `no_effect`);
- zobaczyć liczbę pogorszeń względem referencji i pobrać raporty oraz wyniki.

Do obejrzenia kontrprzykładu wybierz `m4-probes-verified` → `high_confidence_wrong_knee`. Wpływ więzu może być potwierdzony kontrolami, choć dokładność rekonstrukcji się pogarsza. Dane są syntetyczne, co panel zaznacza wprost. Szczegóły metody: [M4](../../Resources/M4-implementation.md).

Panel wykrywa ukończone przebiegi (`completion.json` ze statusem `complete` i tabela metryk) bez ponownego liczenia eksperymentu. Odświeżenie listy wczytuje najnowszy wynik i resetuje filtry. Starsze przebiegi bez lokalnych wyjaśnień nadal można przeglądać. Historia wyników nie jest automatycznie ponownie weryfikowana względem aktualnego kodu.

Przeglądarka nie uruchamia korektora H36M17 na filmach MediaPipe. Zakładka **Porównaj dwa filmy** nadal służy analizie rzeczywistych nagrań; przejście z niej do skalibrowanego korektora wymaga zweryfikowanego mapowania i kalibracji na rzeczywistych danych.

## Uruchomienie na tym komputerze

Z głównego katalogu projektu:

```powershell
cd prototype
..\.venv-video\Scripts\python.exe -m video_poc.app
```

Otwórz **http://127.0.0.1:7860**. Alternatywnie uruchom `prototype/start-video.ps1`. Zatrzymanie wersji uruchomionej z terminala: Ctrl+C. Gdy port jest zajęty, istniejący interfejs może już działać; można też uruchomić `python -m video_poc.app --port 7861`.

1. Wgraj swoje wykonanie i nagranie wzorcowe.
2. Wybierz początek i koniec odpowiadającego sobie fragmentu, najlepiej jednego pełnego powtórzenia. Wartość końca 0 oznacza cały film; limit analizowanego fragmentu to 60 sekund. Kontrolki Gradio pozwalają także odtwarzać i przycinać wejścia. Czasy raportu odnoszą się do faktycznie przekazanego klipu po takim przycięciu.
3. Wybierz zakres ciała i sposób dopasowania: DTW lub równomierny czas względny.
4. Naciśnij **Porównaj wykonanie ze wzorcem**.
5. Obejrzyj feedback, wspólny film ze szkieletami, krzywe i tabelę. Pobierz ZIP z raportem i danymi.

Nagrania powinny przedstawiać jedną osobę, to samo ćwiczenie, ten sam wariant i podobny widok nieruchomej kamery. Program nie weryfikuje automatycznie tożsamości ćwiczenia ani liczby powtórzeń. Dla telefonu z nagraniem HEVC, którego przeglądarka nie odtwarza, użyj MP4 H.264. OpenCV może analizować więcej kodeków niż przeglądarka potrafi wyświetlić.

## Instalacja od zera

Sprawdzono na Windows, Python 3.12. Osobne środowisko nie zmienia zależności starszego POC.

```powershell
python -m venv .venv-video
.\.venv-video\Scripts\python.exe -m pip install -r prototype/requirements-video.txt
cd prototype
..\.venv-video\Scripts\python.exe -m video_poc.setup_model
..\.venv-video\Scripts\python.exe -m video_poc.app
```

Model Full pobierany jest jednorazowo z oficjalnego repozytorium zasobów Google, do `prototype/models`. Skrypt zapisuje URL i SHA256. Zależności w `requirements-video-lock.txt` zapisują wersje środowiska testowego. Analiza nie pobiera modelu automatycznie i nie potrzebuje płatnego API ani GPU.

## Co oznacza wynik

Domyślny wynik to **porównanie opisowe z jednym wzorcem**, a nie normatywna ocena techniki. Pokazuje średnie różnice kątowe, zakresy ruchu, czasy, pokrycie pomiarami i fragmenty największych odchyleń. Nie udaje skalibrowanej oceny 0–100.

Przykładowa struktura komunikatu: „Zgięcie kolana: średnia różnica względem wzorca X°. W Twoim wykonaniu średnio Y°, we wzorcu Z°. Sprawdź fragment A–B s”. Wszystkie liczby pochodzą z pomiarów; tekst korzysta z jednego wspólnego szablonu. Nie ma reguł poprawności przypisanych do nazw ćwiczeń. Profil wybiera deklaratywny zbiór cech w `comparison.py`, a ten sam algorytm porównuje każdą z nich.

Wcześniejszy [model uczonych pojęć](../assessment/README.md) nadal jest dostępny jako osobny moduł. Nie stosujemy jego wag syntetycznych do realnego wideo i nie mapujemy MediaPipe do H36M17 bez audytu. Aby uzyskać „wykonujesz niepoprawnie, ponieważ…”, potrzebny jest model wytrenowany na adnotacjach ekspertów dla tego estymatora i standardu. Podanie jednego filmu wzorcowego nie zastępuje tych etykiet. Obecny tor wideo jest funkcjonalnym etapem zbierania pomiarów i porównywania wykonań, nie dowodem rozwiązania oceny techniki.

## Implementacja i ograniczenia

- MediaPipe Pose Landmarker Full zwraca 33 punkty. Analizowane są faktyczne wyjścia sieci, bez danych syntetycznych w inferencji. Nie deklarujemy zmierzonych metrów z pojedynczej kamery; używane są kąty niewrażliwe na globalną skalę.
- Zgięcia kolan, bioder i łokci oraz uniesienie ramion to geometryczne kąty trzech punktów. Pochylenie tułowia jest kątem względem pionu obrazu, z uwzględnieniem proporcji obrazu — nie skalibrowaną orientacją względem grawitacji.
- Próbkowanie 6–20 Hz; obrazy dla detektora i podglądu mają maksymalny bok 480 px. Przechowywane są timestampy dekodera i indeksy źródłowe; fallback do FPS jest oznaczony w metadanych. Bardzo szybki ruch może wymagać większej rozdzielczości czasowej.
- `min(visibility,presence)` jest wskaźnikiem jakości obserwacji, nie prawdopodobieństwem poprawności. Pomiar wymaga wartości ≥0,5 dla wszystkich używanych punktów. Cecha wymaga ≥60% ważnych próbek w każdym klipie i ≥50% wspólnych po dopasowaniu. To wspólne bramki dostępności, nie progi techniki ćwiczenia.
- Gdy detektor zwróci dwie osoby, klatka jest odrzucona. Detektor nie gwarantuje wykrycia każdej osoby; wymaganie jednego ćwiczącego pozostaje warunkiem nagrania. Nie ma identyfikacji osoby między zasłonięciami.
- DTW ma pasmo ±20% znormalizowanego czasu i kary za rozciąganie ścieżki. Nie porównuje etykiet jakości, tylko dostępne kąty. Dopasowanie może ukryć różnicę tempa; raport podaje osobno oryginalne czasy. DTW pozostaje poza głównymi metrykami rekonstrukcji z M1.
- Brak detekcji i słabe pomiary pozostają NaN; nie są zamieniane na poprawne pozycje. Korektor biomechaniczny nie jest domyślnie uruchamiany, aby nie wymuszać niezweryfikowanego adaptera i kalibracji na nowym estymatorze.
- Ranking opisuje największą średnią różnicę cech. Fragment wskazywany jest przez największą lokalną średnią różnicę w oknie około 0,5 s. To lokalizacja różnicy, nie dowód biomechanicznej przyczyny.
- Film porównawczy ma po lewej Twoje wykonanie, po prawej dopasowany wzorzec. Wzorzec może być spowolniony/przyspieszony przez dopasowanie; podpisy pokazują czasy oryginalne. Wynik nie zawiera audio. Oryginalne wejścia zachowują audio do odtworzenia w interfejsie.

## Pliki i prywatność lokalna

Serwer wiąże się tylko z `127.0.0.1`, bez publicznego linku Gradio. Telemetria Gradio/Hugging Face jest wyłączona w procesie. Podczas analizy nie wysyłamy nagrań do zewnętrznego API. Gradio przechowuje lokalne kopie w `.gradio-cache`; analiza pozostawia pliki w `outputs/video/<czas-id>`. Nie ma automatycznego usuwania. Nie wystawiaj tego POC publicznie jako gotowej usługi wieloużytkownikowej.

ZIP zawiera `report.md`, `feedback.json`, `comparison.mp4`, `comparison.png`, `query_pose.npz`, `reference_pose.npz` i `measurements.npz`. Film wynikowy zawiera wizerunek osoby. JSON zapisuje konfigurację, hashe plików/modelu/kodu i ograniczenia; NPZ zachowuje punkty 2D/3D, jakość, czas i mapowanie. Pełne źródłowe filmy nie są dodawane do ZIP, ale znajdują się w cache interfejsu.

## Sprawdzenie

```powershell
..\.venv-video\Scripts\python.exe -m unittest discover -s tests -v
```

30 testów obejmuje starszy POC oraz nowe porównanie: zerową różnicę identycznych wejść, skalę/translację, monotoniczne dopasowanie, brak osoby, słabą widoczność, znane odchylenie, czas wykonania i zapis wideo.

Przeprowadzono też test pełnego toru z oficjalnym obrazem `pose.jpg` MediaPipe powtórzonym w dwusekundowym klipie. Detekcja jest rzeczywista, ale klip nie zawiera ruchu i nie waliduje oceny ćwiczeń. Sprawdzono w przeglądarce upload dwóch plików, analizę, feedback i odtwarzanie wyniku. Potrzebna pozostaje próba na Twoich właściwych filmach.

Źródła: [MediaPipe Python](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python), [modele i punkty](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker), [Gradio Video](https://www.gradio.app/docs/gradio/video). Karty źródeł są w `Resources/Sources`.

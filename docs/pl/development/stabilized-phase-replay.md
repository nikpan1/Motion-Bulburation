# Stabilizacja pozy i wyrównanie faz

[English](../../en/development/stabilized-phase-replay.md)

Otwórz [Motion Lab](http://127.0.0.1:8772/) i wybierz najnowszy przebieg **Przysiad · stabilizacja i wyrównanie faz**. Zawiera cztery pary nagrań MediaPipe, kontrolę liniową dla głównej pary i wariant YOLO + MotionBERT dla tej samej pary. Archiwalny przebieg S5 jest dostępny z listy przebiegów.

1. W etapie **Stabilizacja pozy** wybierz punkt ciała i odtwórz klipy lub przechodź po klatkach. Nakładki i powiększone ślady pokazują równocześnie surową i ustabilizowaną trajektorię z ostatnich 0,33 s. Romb oznacza punkt uzupełniony przez interpolację. Przesunięcie dla bieżącej klatki podano w pikselach źródłowych. **Punkty 2D** i **Poza 3D** nadal udostępniają osobne widoki surowe i stabilizowane.
2. W **Dopasowaniu** wybierz **DTW fazowe** i kliknij **Pokaż dół obu przysiadów**. Wspólny suwak pokazuje czas od początku każdego nagrania. Domyślny tryb automatyczny korzysta z dopasowania od tego etapu. **Źródłowe tempo** odtwarza każdy klip z jego zapisaną prędkością.
3. **Różnice** i **Wyjaśnienia** korzystają z tej samej mapy czasu. Gdy dopasowanie się nie uda, interfejs pokazuje jego stan i wstrzymuje wskazówkę ruchową.

## Implementacja

[Protokół stabilizacji i dopasowania](../../../configs/s3/stabilized.json) zapisuje okna wygładzania, granice luk i ustawienia DTW. Każdy staw jest wygładzany w czasie źródłowym przez lokalne dopasowanie wielomianu drugiego stopnia z wagami zależnymi od pewności estymacji. Odrzucenie pojedynczego skoku wymaga anomalii czasowej i nieprawidłowej długości odcinka kończyny. Filtr uzupełnia najwyżej dwie klatki między obserwacjami tej samej wybranej osoby i oznacza dodane punkty. Dłuższe luki, brak klatek i niejednoznaczny wybór osoby przerywają trajektorię.

P1 stabilizuje osobno obraz i pozę 3D z MediaPipe. P2 ponownie uruchamia MotionBERT na ustabilizowanych obserwacjach YOLO, a następnie stosuje krótsze okno wygładzania 3D. Obie ścieżki ponownie dopasowują OpenSim w czasie źródłowym i przeliczają porównania, propozycje oraz wyjaśnienia.

DTW fazowe wykorzystuje lokalne zgięcie i kierunek ruchu kolan oraz względne położenie bioder w obrazie, gdy można je oszacować w obu nagraniach. Funkcja kosztu preferuje parowanie wykrytych przedziałów najniższej pozycji. Monotoniczność, pasmo postępu oraz kroki 1:1, 1:2 i 2:1 ograniczają zmianę tempa. Porównanie kątów korzysta z wartości w stopniach z modelu dopasowanego w czasie źródłowym. Gdy ścieżka przejdzie kontrolę, odtwarzacz i porównanie parametrów używają jednej mapy czasu. Na pauzie odtwarzacz pokazuje najbliższą dostępną klatkę źródłową.

## Kontrole lokalne

- W syntetycznej parze o znanej, nieliniowej zmianie tempa i różnicy głębokości 33° błąd p95 wyniósł 47 ms dla fazowego DTW i 424 ms dla dopasowania liniowego. Błąd najniższego punktu wyniósł 30 ms. Różnica w stopniach pozostała widoczna. Przykłady z długą luką, bez fazy wstawania i z dwoma oddzielnymi najniższymi pozycjami zostały wstrzymane.
- Po ponownej estymacji pozy dla rzeczywistego nagrania `r018-c18` i jego kopii o znanej zmianie tempa błąd p95 wyniósł 75 ms dla fazowego DTW i 506 ms dla dopasowania liniowego. Błąd najniższego punktu wyniósł 37 ms. Kopia wykorzystuje najbliższe klatki źródłowe, co daje maksymalnie 17 ms zaokrąglenia przy 30 kl./s. [Wynik próby ze zmienionym tempem](../../../data/poc/runs/s5/phase-review/retimed/summary.json)
- W głównej parze MediaPipe przegląd klatek źródłowych co 100 ms wskazał najniższą pozycję w przybliżeniu od 1,6 do 1,9 s w próbie i od 1,1 do 1,3 s we wzorcu. Przycisk ustawia około 1,81 s i 1,21 s, wewnątrz obu zakresów. W maksimum średniego zgięcia kolan oszacowanego przez OpenSim zapisane dopasowanie mija maksimum wzorca o 8 ms. Liniowe dopasowanie na tych samych ustabilizowanych danych mija je o 209 ms. W pozostałych parach MediaPipe rozjazd maksimów wynosi bezwzględnie około 20 do 93 ms.
- W czterech próbach MediaPipe mediana drugiej różnicy kolejnych pozycji punktów 2D spadła o 74 do 77% dla wspólnych obserwowanych punktów i klatek po normalizacji medianą długości podudzia. W 3D spadła o około 65%. To miara płynności między klatkami. Ocena dokładności pozycji wymaga danych wzorcowych.

[Zapis pomiarów](../../../data/poc/runs/s5/phase-review/quality.json) · [Klatki próby](../../../data/poc/runs/s5/phase-review/query-native-frames.jpg) · [Klatki wzorca](../../../data/poc/runs/s5/phase-review/reference-native-frames.jpg) · [Test przeglądarkowy](../../../data/poc/runs/s5/phase-review/browser.json)

Testy wykorzystują dotychczasowy materiał rozwojowy P4. Ręczne zakresy opisują jedną parę z rozdzielczością użytego zestawu klatek. Wyniki sprawdzają odtwarzanie oraz dają wstępne porównanie dopasowania czasu i płynności.

## Jak odtworzyć

Uruchom z katalogu głównego repozytorium z zapisami bazowymi S2, klipami, modelami i środowiskiem GPU P2.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/stabilized.json --case PM_038-r018-c18 --case PM_038-r019-c17 --case PM_038-r002-c17 --case PM_038-r015-c18 --output data/poc/runs/s3/stabilized-p1
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/stabilized.json --case PM_038-r018-c18 --route P2 --model K2 --output data/poc/runs/s3/stabilized-p2
.venv/Scripts/python.exe -m motion_bulbulation build-demo --stabilized-run data/poc/runs/s3/stabilized-p1 --stabilized-run data/poc/runs/s3/stabilized-p2
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/motion-lab --port 8772
```

Kontrolę liniową uruchom osobno dla `PM_038-r018-c18` z tym samym protokołem i `--method linear`. Dołącz przebieg kolejnym argumentem `--stabilized-run`. Przy Chrome DevTools na porcie 9342 polecenie `node tests/phase_browser_demo.cjs` sprawdza pauzę obu klipów, suwak, przechodzenie po klatkach i zmianę na tempo źródłowe.

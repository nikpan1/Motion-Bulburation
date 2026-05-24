---
title: "M1 — protokół badawczy do konsultacji z promotorem"
version: "0.1"
date: "2026-10-03"
status: "DRAFT_DATA_GATE_OPEN"
basis: ["../AGENTS.md", "../abstract.md", "../masters-plan.md"]
---

# Protokół M1

**Gotowy do konsultacji; jeszcze nie zatwierdzony do finalnego eksperymentu.** Brakuje dostępu i audytu danych oraz akceptacji promotora. Wszystkie decyzje poniżej są propozycjami projektowymi, chyba że wskazano źródło. Nie są wynikami eksperymentów.

## 1. Zakres minimalny i pytania

Tytuł roboczy do zatwierdzenia: **„Korekta sekwencji pozy 3D z pojedynczego wideo z wykorzystaniem więzów biomechanicznych, kalibracji niepewności i weryfikowalnych wyjaśnień”.**

Rdzeń: jeden uczestnik w kadrze, nieruchoma kamera RGB, pełna sylwetka, offline, **przysiad**. Drugi ruch — wstawanie z krzesła — tylko jeżeli audyt laboratoryjnego OpenCap potwierdzi dostęp i kompatybilną referencję. Ćwiczenie wybieramy ze względu na duży, obserwowalny zakres zgięcia kolana i możliwą ocenę powtórzeń; nie dlatego, że estymator osiąga na nim korzystny wynik.

Warunki podstawowe: stały widok przednio-boczny około 45°, dobra widoczność nóg i tułowia, brak cięć i zoomu, jedna tożsamość. To reguła do dopasowania do udokumentowanych kamer po audycie, a nie potwierdzenie, że każda kamera Fit3D ma taki kąt. Widoki boczny i frontalny oraz zasłonięcia będą osobnymi warstwami testów, nie obietnicą niezawodnego działania. Kierunek kamery ustalić z kalibracji i geometrii, bez wybierania najlepszego widoku po poznaniu błędów.

| Pytanie | Minimalny rezultat i dowód | Granica wnioskowania |
|---|---|---|
| RQ1: czy korekta poprawia pozycje i kąty? | Cztery warianty, błąd pozy po jawnej normalizacji i geometrycznego zgięcia kolana | Pełne kliniczne kąty i skala absolutna wymagają dodatkowej walidacji |
| RQ2: czy zachowuje wykonany ruch? | Błąd ROM, ekstremów, trajektorii i asymetrii względem referencji | Bez etykiet nie nazywamy odchyleń „błędami ćwiczenia” |
| RQ3a: czy niepewność wykrywa zawodne wyniki? | Kalibracja przedziałów oraz błąd przy ustalonym pokryciu | Mały zbiór → empiryczna ocena pilotażowa |
| RQ3b: czy ogranicza fałszywe porady? | Tylko dodatkowo, przy niezależnych etykietach eksperta | Wyłączone z minimalnego zakresu, zgodnie z opcjonalnością feedbacku w abstract.md |
| RQ4: czy wyjaśnienie wskazuje wpływ więzu? | Rekord korekty + kontrolowana interwencja i ponowna optymalizacja | Wyjaśnia działanie algorytmu, nie przyczynę ruchu człowieka |

Wymagane: referencja, cztery warianty, audyt mapowania i skali, raport niepewności, interwencje, błędy/failures, odtwarzalne konfiguracje i później framework. Opcjonalne: dashboard, eksperckie porady, drugi ruch/zbiór, SmoothNet lub OpenCap Monocular jako dodatkowy baseline, retargeting. Poza rdzeniem: trening estymatora od zera, dynamika i siły, real time, LLM/Jev, walidacja medyczna.

## 2. Dane i estymator

Dane i otwarte kwestie opisują [audyt](M1-data-feasibility.md) i [manifest](M1-split-manifest.md). Wybór roboczy to Fit3D TRAIN z własnym podziałem osób. Oficjalnego TEST nie użyjemy do własnych metryk wymagających GT. Mierzenie zachowania faktycznych odchyleń wymaga toru referencyjnego i, dla twierdzeń normatywnych, niezależnych adnotacji.

**Estymator: AlphaPose FastPose/Halpe26 → MotionBERT-Lite, checkpoint demo wskazany w docs/inference.md.** Wybór wynika ze zgodności H36M17, jawnego adaptera i dostępnych zasobów [L03](Sources/03-motionbert-2023.md). Nie jest wyborem na podstawie naszych wyników, bo takich nie ma.

| Kandydat | Ocena dla rdzenia |
|---|---|
| MotionBERT + AlphaPose | Wybrany warunkowo; prosty wspólny szkielet, zachowane confidence 2D; skala i działanie do sprawdzenia |
| POT/UGRN | Ważny konkurent naukowy; sam estymator zawiera refinement, zasoby niepotwierdzone |
| BioPose | Bogatsza biomechanika; inna reprezentacja i niepotwierdzona kompletna dystrybucja |
| OpenCap Monocular | Najbliższy system; dużo zależności i wbudowana korekta utrudniają izolację własnego modułu |

MotionBERT ma Apache-2.0 w kodzie, AlphaPose deklaruje użytek niekomercyjny. Licencje checkpointów, detektora i użytych danych sprawdzić oddzielnie przed instalacją/publikacją. Zapisać commit, config, hash wag, zależności, system, CPU/GPU, CUDA i sposób inferencji. Nie potwierdzono tu kompatybilności z komputerem użytkownika.

Adapter musi odtwarzać **indeksy klatek źródłowych** z detektora. Brak detekcji nie może skracać sekwencji i przesuwać synchronizacji. Zachować surowe 2D, confidence, surowe 3D, maski i timestampy. Wszystkie warianty korzystają z dokładnie tych samych wyjść front-endu; bez ponownej detekcji dla wybranej metody.

## 3. Wspólna reprezentacja i pomiary

Wspólny układ oceny: prawoskrętny układ kamery, ze zweryfikowanymi osiami i jednostką; następnie pozycje względem miednicy. Dokładną macierz transformacji zatwierdzić na próbce. Nie wolno ustalać znaku osi przez minimalizację błędu testu.

Docelowa numeracja H36M17 zgodna z odczytanym adapterem MotionBERT:

| Indeks | Nazwa semantyczna | Źródło wejścia Halpe26 |
|---|---|---|
| 0 | pelvis | 19 |
| 1, 2, 3 | right hip, knee, ankle | 12, 14, 16 |
| 4, 5, 6 | left hip, knee, ankle | 11, 13, 15 |
| 7 | spine | średnia 18 i 19 |
| 8 | thorax/neck | 18 |
| 9 | nose/head-proxy | 0 |
| 10 | head | 17 |
| 11, 12, 13 | left shoulder, elbow, wrist | 5, 7, 9 |
| 14, 15, 16 | right shoulder, elbow, wrist | 6, 8, 10 |

Źródło: [dataset_wild.py](https://raw.githubusercontent.com/Walter0807/MotionBERT/main/lib/data/dataset_wild.py). To odczytany mapping **wejścia**, nie gwarancja anatomicznej zgodności wyjścia 3D ani numeracji Fit3D. Indeksy referencji należy odczytać z rzeczywistego wydania i zapisać osobno. Punkty 7–10 wymagają szczególnej ostrożności.

Główna ocena pozy: sześć punktów kończyn dolnych (1–6), bez miednicy o zerowym błędzie po root alignment. Pełne H36M raportować pomocniczo po akceptacji mapowania. Wykluczyć punkty niezgodne semantycznie zamiast dobierać dowolny „najbliższy” punkt.

**Kąt kolana:** dla biodra h, kolana k i kostki a:
`theta = 180° - acos(clip(dot(h-k,a-k)/(norm(h-k)*norm(a-k)),-1,1))`.
Zero oznacza geometrycznie wyprostowaną kończynę. Oba boki osobno i średnia. Odrzucić zerowe/nieprawidłowe segmenty z flagą jakości; nie zastępować ich kątem 0°. To kąt trzech punktów, nie pełny kliniczny rozkład rotacji stawu — zob. [L10](Sources/10-opencapbench-2025.md).

**Skala:** demo MotionBERT nie potwierdza skali metrycznej. Podstawowy wynik pozy będzie jawnie nazwany **SN-MPJPE (jednostki długości podudzia)**:
- `r_tj = x_tj - x_t,pelvis`;
- `s_pred`: mediana długości lewego/prawego podudzia surowego estymatora po ważnych klatkach całej sekwencji;
- `s_ref`: analogiczna mediana referencji, używana wyłącznie przez ewaluator;
- `SN-MPJPE = mean(norm(r_pred/s_pred - r_ref/s_ref))`.
Stałe `s_pred` wyliczone z raw obowiązuje wszystkie cztery warianty. Nie przeskalowywać każdej metody lub klatki do GT. Normalizacja usuwa błąd globalnej skali i ogranicza zakres twierdzenia; nie jest standardowym N-MPJPE z dopasowaniem least squares. Jeśli skali nie można wyznaczyć, sekwencja ma status nieważnej dla tej metryki i jest liczona w failures.

Dodatkowy MPJPE w mm wolno raportować dopiero po ustaleniu metrycznej skali wejścia niezależnie od referencji testowej, np. z dozwolonego pomiaru wzrostu, i walidacji transformacji. PA-MPJPE może być diagnostyką, ale nie głównym wynikiem: wyrównanie obrotu/skali może ukryć rzeczywisty błąd.

**Czas i maski:** resampling referencji na timestampy RGB według znanej transformacji czasu. Bez dynamic time warping w głównych metrykach. Maska ważności referencji jest wspólna dla metod i nie zależy od ich wyników. Raportować również własną dostępność predykcji każdej metody oraz wspólny zbiór ważnych predykcji, aby błędy solvera nie poprawiały średniej przez selekcję.

## 4. Cztery warianty

| Wariant | Operacja | Reguła uczciwego porównania |
|---|---|---|
| B0 raw | Zamrożony estymator, tylko wspólne mapowanie/układ/skala | Wewnętrzna temporalność MotionBERT pozostaje częścią B0 |
| B1 smoothing | Savitzky–Golay, osobno każda współrzędna, polyorder=2, mode=interp | Kandydaci okna 0,10/0,20/0,30 s, najbliższa nieparzysta liczba próbek >2; wybór na DEV |
| B2 fixed | Jawna optymalizacja: dopasowanie obserwacji, stałość długości segmentów, regularizacja czasowa | Stałe wagi obserwacji; ten sam solver, inicjalizacja i segmenty co B3 |
| B3 proposed | B2 z wagami zależnymi od empirycznie skalibrowanego błędu obserwacji | Żadnych dodatkowych danych lub innych wejść niż B2 |

Braki do 0,10 s można liniowo interpolować we wspólnym etapie przygotowania, zachowując flagę „imputed”; dłuższe luki dzielą sekwencję. Nie łączyć fragmentów filtrem przez lukę. Fragment krótszy od okna filtra zachowuje raw i flagę fallback. Wszystkie takie przypadki raportować; ablacją będzie brak interpolacji. Progi to decyzje projektowe do sprawdzenia na DEV.

Robocza funkcja celu dla pozy znormalizowanych `z`:

`E(z) = mean_valid[w_tj * ||z_tj - z_raw_tj||²] + lambda_L * mean_edges[(||z_ta-z_tb||-L_ab)²] + lambda_T * mean_valid[||d²z/dt²||²]`.

`L_ab` to mediana segmentu w ważnych surowych obserwacjach tej sekwencji, bez dostępu do GT. Nie wymuszać równości lewej i prawej strony, idealnego przysiadu, symetrii kątów ani docelowej głębokości. Miękkie więzy nie mają „naprawiać techniki”. Minimalny model nie opisuje pełnej dynamiki ani orientacji kości wokół własnej osi.

Pozycje i długości są bezwymiarowe po normalizacji; przyspieszenie ma jednostkę 1/s², więc `lambda_T` ma jednostkę s⁴. Uśrednianie liczników po ważnych elementach zapobiega zmianie skali celu wraz z liczbą klatek. Domyślny projekt nie zawiera arbitralnych klinicznych limitów kątów. Ich dodanie wymaga źródła, uzasadnienia i osobnej ablacji.

Na M3/M4 ustalić solver, tolerancje, limit iteracji i kryteria awarii. Start obu optymalizacji z raw. Na błąd solvera: zachować raw jako oznaczony fallback, zgłosić awarię i nie opisywać go jako udanej korekty.

## 5. Niepewność i unikanie przecieku danych

Minimalna cecha niezawodności: confidence punktu 2D, przeniesione wraz z informacją o źródle/derywacji. Dla kąta stosować minimum confidence trzech składowych; dla punktu wyliczanego zachować też pochodzenie. Braki nie otrzymują sztucznie wysokiej pewności. Rozszerzenia o niespójność czasową lub rozrzut predykcji można wybrać tylko na DEV.

**Kalibracja wag:** na CAL-W dopasować wcześniej wybraną na DEV prostą monotoniczną funkcję `v(c)` przewidującą średni kwadrat błędu znormalizowanej pozy raw. Dla B3 `w=1/(v(c)+epsilon)`, przycięte do ustalonych na DEV granic i przeskalowane do średniej 1 po ważnych obserwacjach. Dla B2 wszystkie `w=1`. Niska pewność zwiększa względny wpływ regularizacji; może to szkodzić rzeczywistym odchyleniom, co jest przedmiotem RQ2. `v` nazywamy estymowanym błędem, nie identyfikacją czystej wariancji aleatorycznej.

**Kalibracja wyjścia:** dopiero po zamrożeniu B3 na osobnym CAL-O dopasować empiryczne kwantyle bezwzględnego błędu kąta w ustalonych na DEV grupach przewidywanego ryzyka. Dają przedziały wokół predykcji, przycięte do [0°,180°]. Nieliczne grupy i minimalne liczności ustalić wcześniej; przy braku próbek scalić grupy według zamrożonej reguły. Osobno skalibrować B0/B1/B2 dla porównania, korzystając z tego samego CAL-O i budżetu.

Oceniać poziomy 50%, 80%, 90%, 95%: empiryczne pokrycie, średnią szerokość, wykres reliability i średnią bezwzględną różnicę pokrycia od nominalnego. Ta ostatnia jest zdefiniowaną tutaj miarą przedziałową, nie klasyfikacyjnym ECE. Z jednym uczestnikiem CAL-O nie ma podstaw do gwarancji dla nowej populacji — [L12](Sources/12-calibrated-regression-2018.md), [L13](Sources/13-conformal-2019.md).

Dodatkowo:
- Spearman(ryzyko, błąd), z osobnym raportowaniem po osobach;
- risk–coverage przy retention 100/90/75/50%, porównanie z raw confidence i losowym rankingiem;
- błąd i liczba odrzuceń w każdej osobie, widoku i typie ruchu;
- abstencja przy długiej luce, braku skali i błędzie solvera; dodatkowy próg ryzyka wybrać na kalibracji według reguły zamrożonej na DEV.

Krzywa sortowana na teście jest diagnostyką rankingu, nie doborem progu wdrożenia. Próg operacyjny musi pochodzić z kalibracji. Nie używać referencji testowej do wyboru najlepszego pokrycia.

## 6. Metryki i zachowanie ruchu

**Współgłówne:** średni bezwzględny błąd geometrycznego zgięcia kolana [°] i SN-MPJPE sześciu punktów nóg. Dla każdej sekwencji policzyć błąd, następnie średnią po sekwencjach danej osoby, następnie równoważną średnią po osobach. Osobno lewa/prawa strona i ćwiczenia; nie ważymy osób długością filmu.

Metryki dodatkowe:
- RMSE kąta, 95. percentyl błędu, udział klatek z błędem >10°; 10° to próg analityczny, nie medyczny;
- błąd ROM = różnica między `max(theta)-min(theta)` metody i referencji, signed i absolute;
- błąd wartości i czasu maksimum zgięcia; powtórzenia według adnotacji danych, nie według metody;
- błąd asymetrii `theta_left-theta_right`;
- błąd prędkości/przyspieszenia wobec referencji, z kontrolą szumu różniczkowania; sama mała amplituda przyspieszenia nie oznacza poprawy;
- względna zmienność długości segmentów, wielkość korekty, czas obliczeń i pamięć;
- liczba/udział braków, fallbacków, awarii i wykluczeń z uzasadnieniem.

Dla rzeczywistych, etykietowanych zmian ruchu (np. OpenCap naturalny vs zmodyfikowany) najpierw zdefiniować mierzalną cechę i jej referencyjną zmianę. Ocenić, czy rekonstrukcja zachowuje znak i wielkość tej zmiany. Asymetria obciążenia stóp nie jest tym samym co asymetria kąta kolana: bez sił nie deklarujemy zachowania obciążenia.

Bez etykiet wystarczy węższy test zachowania cech każdej referencyjnej trajektorii. Syntetyczny szum, usuwanie punktów i zamiany lewo/prawo testują odporność estymacji, nie stanowią dowodu zachowania rzeczywistych błędów ćwiczenia.

## 7. Wyjaśnienia korekty

Rekord: ID sekwencji, klatki/punktu, wartość raw i corrected, wielkość przesunięcia, rodzina więzu, waga, residual przed/po, status solvera, wersja konfiguracji. Tekst generowany z szablonu, np. „Po osłabieniu więzu długości segmentu zmiana pozycji kolana wyniosła …”; żadnych niezmierzonych twierdzeń o przyczynach ruchu.

Dla każdej rodziny więzów `k`:
1. Rozwiązać pełny cel i cel z `lambda_k=0`, od tej samej inicjalizacji raw.
2. Policzyć lokalny wpływ `I_k=mean(||z_full-z_without_k||)` oraz zmianę kąta.
3. Zweryfikować kierunek działania i stabilność przy `0.5*lambda_k`; kontrola solvera: ten sam cel uruchomiony ponownie.
4. Nie przypisywać różnicy więzowi, jeśli jedna optymalizacja nie zbiegła; oznaczyć wyjaśnienie jako nieweryfikowalne.

Unikamy testu tautologicznego: jeśli usunięcie więzu służy wygenerowaniu opisu, samo odczytanie tego samego wyniku nie jest niezależną walidacją. Dodatkowe sprawdzenia to interwencja połowiczna, kontrola nieaktywnego więzu i stabilność wobec inicjalizacji. Ranking residuali celu jako prosty baseline porównać z rankingiem faktycznych wpływów.

Raportować odsetek zgodnych kierunków, top-1 zgodność wskazanego więzu z największym wpływem interwencji, rozkład wpływów, liczbę wyjaśnień niejednoznacznych i solver failures. Współdziałające więzy mogą mieć nierozdzielny wpływ; nie wymuszać jedynego wyjaśnienia. Próg istotnego numerycznie wpływu ustalić na DEV z tolerancji solvera, nie na testowych przykładach.

## 8. Strojenie, zamrożenie i analiza

Podział: [specyfikacja manifestu](M1-split-manifest.md). DEV służy do wyboru formy funkcji celu, hiperparametrów, cech i procedur kalibracji. Walidacja wewnętrzna rozłączna po osobach. CAL-W i CAL-O wykonują wyłącznie wcześniej ustalone dopasowanie; nie wolno po ich wynikach zmieniać formy metody bez nowej wersji protokołu.

Każdy wariant ma jawny rejestr prób. B2 i B3 otrzymują jednakowy budżet wyszukiwania wspólnych parametrów, np. maksymalnie 20 konfiguracji na wariant jako limit projektowy. Najpierw minimalizować MAE kolana na DEV, rozstrzygać remisy SN-MPJPE; udokumentować kompromis z ROM. Dodatkowa ablacja B2/B3 ze wspólnymi lambda izoluje efekt wag od efektu osobnego strojenia.

Zamrozić: release/manifest i hashe, mapowanie, kamery, maski, metryki, kod/commit, wagi front-endu, konfiguracje, solver, oba kalibratory i progi, listę testów odporności i seed. Otwarcie GT testu tylko w ewaluatorze. Poprawki po wyniku testowym oznaczać jako analizę eksploracyjną; nie powtarzać strojenia na tej samej referencji i nazywać go nowym testem.

Przy dwóch osobach testowych podstawą są **parowane różnice dla każdej osoby, średnia i zakres**, bez pozornie precyzyjnego CI z bootstrapu klatek. Nie deklarujemy istotności populacyjnej. Jeśli większy manifest lub uprzednio ustalona walidacja zewnętrzna dostarczy wystarczającej liczby osób, przed zamrożeniem można przyjąć bootstrap uczestników z zachowaniem par metod. Powtórzenia i kamery nie są niezależnymi osobami.

Nie ustanowiono klinicznego minimalnego efektu. Próg praktycznie ważnej poprawy można określić z promotorem na podstawie jakości referencji i DEV przed testem; bez takiego uzasadnienia raportować wielkości efektów zamiast twierdzić „znacząca klinicznie poprawa”. Wyniki negatywne są pełnoprawną odpowiedzią.

## 9. Kryterium zamknięcia M1

- [x] Zakres roboczy i mapowanie pytań na rezultaty.
- [x] Przegląd, macierz, prowizoryczny wkład i warunki jego obalenia.
- [x] Propozycja estymatora, czterech wariantów i mierzalnej oceny.
- [x] Specyfikacja podziału i reguły zamrożenia.
- [ ] Potwierdzenie tematu i granic pracy z promotorem.
- [ ] Uzyskanie danych i odczyt warunków użycia.
- [ ] Audyt rzeczywistej próbki: jednostki, osie, czas, braki, referencja.
- [ ] Manifest rzeczywistych ID oraz potwierdzenie dostępności wybranego ćwiczenia.
- [ ] Ostateczne zatwierdzenie mapowania i skali, ewentualnie zmiana zakresu.

**Decyzja:** dokumentacyjna część M1 przygotowana; bramka danych i uzgodnienie z promotorem pozostają otwarte.


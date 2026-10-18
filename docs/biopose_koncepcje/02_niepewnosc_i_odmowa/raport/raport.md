# Poza z niepewnością i prawem do odmowy

**Koncepcja 02 — kalibracja wiarygodności po korekcie biomechanicznej i selektywna estymacja przy zasłonięciach.**

Proponowany tytuł: **„Kalibrowana estymacja niepewności biomechanicznie korygowanej pozy człowieka z wyjaśnialnym mechanizmem odmowy predykcji”**.

> Status: projekt pracy magisterskiej, research do 18.10.2026. Praca nie ma jeszcze wyników na rzeczywistym wideo. Dołączono uruchomiony eksperyment syntetyczny z jawnym podziałem kalibracja/test.

## 1. Kontekst i problem

Jedno zdjęcie zasłoniętej nogi może odpowiadać kilku różnym pozom 3D. Estymator zwracający tylko jedną pozę ukrywa tę niejednoznaczność. Dodanie ograniczeń anatomicznych może zmniejszyć rozrzut hipotez, lecz niekoniecznie błąd: wszystkie hipotezy mogą zostać przesunięte w tę samą błędną stronę.

Wielohipotezową estymację rozwijają D3DP i DiffPose Holmquista i Wandta [R07](https://arxiv.org/abs/2303.11579)[R08](https://openaccess.thecvf.com/content/ICCV2023/html/Holmquist_DiffPose_Multi-hypothesis_Human_Pose_Estimation_using_Diffusion_Models_ICCV_2023_paper.html). CUPS łączy już niepewność pozy i kształtu z kalibracją konforemną [R06](https://proceedings.mlr.press/v267/zhang25g.html). Dlatego hasło „pierwsza konforemna estymacja pozy” byłoby nieuzasadnione. Konkretny problem tej pracy brzmi: **co dzieje się z wiarygodnością przedziałów po biomechanicznej korekcie i kiedy system powinien wstrzymać wynik?**

## 2. Cel pracy

Opracować metodę, która zwraca pozę, zbiór dopuszczalnych wartości i jednoznaczny status: zaakceptowano, wymagana kontrola albo brak wystarczających danych. Wyjaśnienie ma wskazywać źródło odmowy: zasłonięcie, duży rozrzut głębokości, konflikt z ograniczeniami lub warunki odmienne od kalibracji.

H1: kalibracja wykonana **po całym stałym pipeline korekty** zapewnia lepszą zgodność deklarowanego i empirycznego pokrycia niż użycie przedziałów z surowego estymatora. H2: kalibracja na jednostce odpowiadającej osobie lub pełnej sekwencji daje wiarygodniejsze pokrycie całych ruchów niż kalibracja na wymieszanych klatkach. H3: odmowa oparta na szerokości przedziału i konflikcie biomechanicznym obniża błąd zaakceptowanych wyników przy określonym koszcie odrzuceń.

## 3. Motywacja

W systemie analizy ruchu brak wyniku może być bardziej użyteczny niż precyzyjnie wyglądająca liczba bez pokrycia w danych. Użytkownik powinien wiedzieć, czy powtórzyć ujęcie, odsłonić kończynę czy zaakceptować pomiar. Praca jest atrakcyjna dla laboratoriów stosujących estymację poza warunkami treningowymi oraz twórców narzędzi do zdalnej analizy ruchu. Nie projektuje systemu certyfikowanej ochrony przed kolizją ani nie wywodzi bezpieczeństwa z samego pokrycia statystycznego.

## 4. Zakres pracy

Jedna osoba w krótkich klipach; kończyny dolne i kąty zgięcia jako główne wielkości wynikowe. Wariant minimalny wykorzystuje mały ensemble lub perturbacje wejściowych keypointów zamiast treningu modelu dyfuzyjnego. D3DP stanowi ambitniejsze rozszerzenie. Jeden stały moduł biomechaniczny podlega kalibracji wspólnie z estymatorem.

Ograniczamy początkowo długość klipu, FPS i listę stawów, ponieważ „90% pokrycia sekwencji” musi określać, jak długiej sekwencji i ilu wartości dotyczy. Zbiór predykcyjny pojedynczego kąta, wszystkich kątów jednej klatki i całej sekwencji to trzy różne obiekty. Nie będą raportowane zamiennie.

## 5. Zastosowana metoda

Hipotezy pozy przechodzą przez ten sam solver. Dla kąta lub współrzędnej powstają środek `μ` i dodatnia skala niepewności `s`. W zbiorze kalibracyjnym oblicza się:

```text
r_i = max po t,j |y_i,t,j − μ_i,t,j| / max(s_i,t,j, ε)
k = ceil((n + 1) × (1 − α))
q = k-ta statystyka pozycyjna r_1,...,r_n
C_i,t,j = [μ_i,t,j − q s_i,t,j, μ_i,t,j + q s_i,t,j]
```

Jeśli `k > n`, poprawną granicą jest nieskończoność, a nie obcięcie indeksu do `n`. Zmiana solvera, wag, selekcji hipotez lub reguły skalowania po kalibracji wymaga ponownej kalibracji. W przypadku 3D można stosować normę euklidesową zamiast wartości bezwzględnej, lecz odpowiada ona kuli w przestrzeni pozycji, nie przedziałowi kątowemu.

Klasyczny argument pokrycia wymaga wymienności jednostek kalibracji i testu [R18](https://arxiv.org/abs/2107.07511). Zależne klatki nie stają się niezależne przez losowy shuffle. W podstawowej wersji jednostką jest nowa osoba z ustalonym zestawem klipów, a wynik niezgodności bierze maksimum po tych klipach. Wariant sekwencyjny można stosować przy uzasadnionej wymienności sekwencji; ograniczenie musi być jawne. Pokrycie jest marginalne, nie warunkowe dla każdej osoby czy każdej pozy. CUPS jest ważnym odniesieniem dla dyskusji niewymienności [R06](https://proceedings.mlr.press/v267/zhang25g.html).

Nie przecinamy bezwarunkowo gotowego zbioru z „anatomicznie poprawnymi” pozami. Jeśli prawdziwa poza leży poza przyjętym modelem, przecięcie usuwa ją i może zniszczyć pokrycie. Kalibracji podlega wynik po projekcji; błąd modelu pozostaje częścią reszt. Odrębne zbiory kalibracyjne dla poziomów zasłonięcia są możliwe tylko przy wystarczającej liczbie jednostek w każdej grupie.

## 6. Materiał lub obiekt badań

| Materiał | Zastosowanie | Ograniczenie |
|---|---|---|
| MoVi [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | Podział po osobach na rozwój, kalibrację i test | Podzbiory muszą zawierać wymagane sparowane modalności |
| Human3.6M [R14](https://vision.imar.ro/human3.6m/description.php) | Porównanie z literaturą liftingu 3D | Mała liczba osób nie wystarcza do mocnych gwarancji populacyjnych |
| 3DPW [R15](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html) | Test zmiany domeny | Nie zakładać, że pokrycie z laboratorium przenosi się na warunki naturalne |
| Kontrolowane maski i zakłócenia | Pomiar zależności od zasłonięcia | Osobno maski obrazu i usunięcie keypointów |

Przykładowy plan MoVi to 50 osób do rozwoju, 20 do kalibracji i 20 do testu, jeśli dostępność prób na to pozwoli. Przy 20 osobach kalibracyjnych kwantyl 90% ma indeks 19 — jego rozdzielczość jest zgrubna. Nie obiecujemy wąskich zbiorów dla tak małego `n`. Jeśli checkpoint widział osoby z MoVi poprzez AMASS, test nie jest testem na nieznanych osobach; potrzebny jest audyt pretrainingu i odpowiednie zawężenie wniosku.

## 7. Najważniejsze wyniki

Docelowe wyniki: krzywe nominalnego i empirycznego pokrycia, szerokości zbiorów, ryzyko–odsetek zaakceptowanych wyników oraz rozbicie po widoczności stawów i domenie. Brak wyników rzeczywistych na obecnym etapie.

**Zmierzone w demonstratorze:** 400 niezależnych sekwencji kalibracyjnych i 400 testowych, każda po 40 klatek i 3 kąty; ziarno 20261018. Zależność czasowa występuje wewnątrz sekwencji, nie między nimi.

| Miara | Wariant / przed | Wariant / po |
|---|---|---|
| Pokrycie całej sekwencji, poziom nominalny 90% | 0.00% (przedział punktowy) | 90.25% (kalibracja sekwencji) |
| Średnia pełna szerokość przedziału | — | 31.08° |
| Pokrycie po zwiększeniu szumu ×1,8 | Brak ponownej kalibracji | 6.75% |

Naiwny przedział jest projektowany dla pojedynczej wartości, więc nie należy oczekiwać 90% pokrycia wszystkich 120 wartości jednocześnie; dodatkowo jego skala jest celowo niedoszacowana. Wynik obrazuje różnicę celu kalibracji oraz utratę wiarygodności po zmianie rozkładu. Szerokość zbiorów pokazuje cenę pokrycia. Nie dowodzi gwarancji dla rzeczywistych użytkowników.

Pełne liczby i parametry: [metryki.json](../demo/wyniki/metryki.json); dane do odtworzenia: [dane.npz](../demo/wyniki/dane.npz).

Przedział może mieć odpowiednie pokrycie i być praktycznie bezużyteczny, jeśli jest bardzo szeroki. Dlatego sukces wymaga jednoczesnej analizy pokrycia i szerokości. Robocze kryterium: przy zadanym poziomie 90% zmniejszyć odchylenie pokrycia względem baseline’u, a następnie porównać szerokość metod o podobnym pokryciu. Dla polityki odmowy porównać błąd przy jednakowym udziale akceptacji, np. 80%. To plan oceny, nie zapowiedź przewagi.

## 8. Wniosek lub wkład pracy

Wkładem może być protokół pokazujący, które operacje biomechaniczne niszczą kalibrację, oraz metoda kalibracji i wyjaśnialnej odmowy działająca dla gotowego estymatora. Ambicja teoretyczna dotyczy właściwego określenia jednostki pokrycia i założeń. Nie obiecujemy gwarancji na dowolnej zmianie domeny ani nowej ogólnej teorii conformal prediction.

## 9. Architektura i uruchamialny pipeline

![Pipeline: wideo → wiele hipotez → wspólna korekta biomechaniczna → kalibracja na oddzielnych danych → zbiory predykcyjne → akceptacja albo odmowa z powodem.](../wizualizacje/pipeline.svg)

| Moduł | Dane | Szczegół implementacyjny |
|---|---|---|
| Adapter wideo | `[T,J,2]`, maski, kamera | Zapisuje również widoczność i brakujące punkty |
| Generator hipotez | `[H,T,J,3]` | Na start H=8–16, parametr konfiguracyjny |
| Korekta | Hipotezy → poprawione hipotezy | Te same parametry w kalibracji i teście |
| Score | Referencja + wynik → jeden skalar na jednostkę | Maksimum normalizowanego błędu |
| Kalibrator | `scores.npy` → `q.json` | Zapis n, α, definicji jednostki i hasha modelu |
| Selekcja | Poza, przedziały, konflikt → status | Progi ustalone na walidacji, poza testem |
| Eksport | JSON + CSV + wizualizacja | Kolor stawu odpowiada szerokości, nie „pewności” bez definicji |

**Uruchamialny demonstrator** tworzy niezależne syntetyczne sekwencje kątów, skorelowany w czasie szum i odcinek zwiększonej niepewności. Kalibruje po ograniczeniu kątów do zakresu modelu, liczy pokrycie ID i po zmianie rozkładu. Nie generuje obrazów i nie uruchamia D3DP ani CUPS. Produkcyjny moduł odmowy, estymacja 3D i grupowanie po rzeczywistych osobach pozostają do implementacji.

Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](../demo/demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](../demo/uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.

Przyszły interfejs, obecnie specyfikacja:

```text
python -m biopose predict --hypotheses 16 --split calibration
python -m biopose calibrate --unit person --alpha 0.10
python -m biopose predict --split test --calibrator q.json
python -m biopose evaluate-coverage --unit person --strata visibility,domain
```

## 10. Eksperymenty i wyjaśnienia

Baselines: pojedyncza predykcja z confidence detektora; nieskalibrowany ensemble; kalibracja przed korektą; kalibracja po korekcie; kalibracja klatkowa i grupowa. Porównanie z CUPS będzie pełne tylko po uruchomieniu dostępnej implementacji przy zgodnej reprezentacji i danych; bez tego pozostaje porównaniem metodologicznym.

Raportujemy MPJPE, MAE kątów, pokrycie marginalne i jednoczesne, medianę i 90. percentyl szerokości, pole pod krzywą ryzyko–akceptacja oraz opóźnienie na klip. Pokrycie podgrupy nie wynika z pokrycia globalnego: każdy rodzaj zasłonięcia dostaje osobny wynik z liczebnością. Przedziały ufności wyznacza się na poziomie niezależnych osób lub niezależnie wygenerowanych sekwencji w symulacji.

Wyjaśnienie „brak obserwacji lewej kostki zwiększył szerokość” sprawdza się, przywracając tę obserwację i ponawiając pipeline. Kontrola: przywrócenie losowego punktu o podobnym confidence. Oceniane są trafność wskazania źródła niepewności i faktyczna redukcja szerokości. Wykrywanie OOD to alarm heurystyczny, a nie dowód, że wszystkie niewykryte próbki są zgodne z rozkładem.

## 11. Wykonalność, ryzyka i plan

24 tygodnie: 1–4 dane i bazowa estymacja; 5–8 hipotezy i solver; 9–12 kalibracja; 13–17 zasłonięcia i zmiana domeny; 18–20 odmowa i wyjaśnienia; 21–24 analiza. Jedna GPU 12–24 GB, przetwarzanie offline i cache predykcji są założeniami organizacyjnymi do sprawdzenia pilotażem. Demonstrator działa na CPU.

Ryzyko główne: za mało niezależnych osób, aby kalibracja była precyzyjna. Wersja minimalna bada poprawność metod na symulacji i wyraźnie ograniczoną walidację empiryczną. Nie rozszerza sztucznie próbki przez uznanie tysięcy klatek tej samej osoby za tysiące niezależnych przykładów. Ryzyko kosztu dyfuzji ogranicza ensemble małych modeli lub perturbacje wejścia; trzeba wtedy uczciwie opisać, jaki rodzaj niepewności reprezentują.

**Omówienie w 60 sekund:** „Po estymacji i korekcie pozy nie zwracam jedynie jednego szkieletu. Kalibruję zakres błędu na oddzielnych osobach i mierzę, czy obejmuje on cały ruch. System potrafi odmówić wyniku i wskazać brakującą obserwację. Najważniejszy eksperyment sprawdzi, czy biomechanika nie daje pozornej pewności, zwłaszcza przy zasłonięciach i zmianie domeny”.

## Wizualizacja wykonanego demonstratora

![Dane syntetyczne: wykres mechanizmu i jego ograniczeń. Wszystkie kluczowe liczby oraz interpretację podano również w sekcji „Najważniejsze wyniki”.](../demo/wyniki/eksperyment.svg)

Wykres został wygenerowany z dołączonego kodu. Wszystkie dane wejściowe do odtworzenia znajdują się w `demo/wyniki/dane.npz`.

## Literatura i źródła

Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: 18.10.2026. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.

- **R01.** Zhu i in. (2023). [MotionBERT: A Unified Perspective on Learning Human Motion Representations](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html). ICCV. Status: publikacja konferencyjna; abstrakt i oficjalne repozytorium.

- **R06.** Zhang, Carlone (2025). [CUPS: Improving Human Pose-Shape Estimators with Conformalized Deep Uncertainty](https://proceedings.mlr.press/v267/zhang25g.html). ICML / PMLR 267. Status: publikacja konferencyjna; oficjalny abstrakt, pomocniczo tekst arXiv v1.

- **R07.** Shan i in. (2023). [Diffusion-Based 3D Human Pose Estimation with Multi-Hypothesis Aggregation](https://arxiv.org/abs/2303.11579). ICCV. Status: publikacja konferencyjna; abstrakt i karta CVF.

- **R08.** Holmquist, Wandt (2023). [DiffPose: Multi-hypothesis Human Pose Estimation using Diffusion Models](https://openaccess.thecvf.com/content/ICCV2023/html/Holmquist_DiffPose_Multi-hypothesis_Human_Pose_Estimation_using_Diffusion_Models_ICCV_2023_paper.html). ICCV. Status: publikacja konferencyjna; karta i abstrakt.

- **R13.** Ghorbani i in. (2021). [MoVi: A large multi-purpose human motion and video dataset](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157). PLOS ONE 16(6):e0253157. Status: artykuł recenzowany; strona danych i narzędzi.

- **R14.** Ionescu, Papava, Olaru, Sminchisescu (2014). [Human3.6M: Large Scale Datasets and Predictive Methods for 3D Human Sensing in Natural Environments](https://vision.imar.ro/human3.6m/description.php). IEEE TPAMI 36(7). Status: oficjalna dokumentacja, publikacja i EULA.

- **R15.** von Marcard i in. (2018). [Recovering Accurate 3D Human Pose in the Wild Using IMUs and a Moving Camera / 3DPW](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html). ECCV / oficjalny protokół. Status: oficjalny protokół i licencja.

- **R18.** Angelopoulos, Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511). arXiv:2107.07511; rewizja 2022. Status: praca metodologiczna; abstrakt i opis zakresu.

## 12. Przykładowe zastosowanie produkcyjne — MeasureReady

**Aplikacja mobilna pomagająca nagrać ruch w jakości wystarczającej do jego pomiaru.** Odbiorcami mogliby być użytkownicy wykonujący zadania ruchowe w domu oraz specjaliści przeglądający przesłane sesje. MeasureReady to nazwa robocza. Główną funkcją produktu byłaby ocena, czy z konkretnego nagrania da się wyprowadzić użyteczny wynik i co poprawić przy kolejnej próbie.

### Przykładowy scenariusz użycia

Użytkownik otrzymuje zadanie nagrania siadania i wstawania z krzesła. Aplikacja pokazuje instrukcję ustawienia telefonu i sprawdza, czy całe ciało mieści się w kadrze. Po nagraniu system analizuje ruch. Jeśli krzesło zasłoniło kolano przez większość klipu, zamiast pojedynczej liczby wyświetla: „Nie można wiarygodnie ocenić zgięcia kolana z tego ujęcia. Przy następnej próbie ustaw telefon zgodnie z pokazanym widokiem bocznym”. Przy poprawnej próbie zapisuje wynik z przedziałem niepewności i przekazuje go do panelu specjalisty.

Powtórne nagranie jest nową próbą ruchu. Aplikacja zachowuje oba pliki i nie przedstawia późniejszego ujęcia jako dodatkowej obserwacji tej samej wcześniejszej pozy.

### Najważniejsze funkcje produktu

| Funkcja | Co widzi użytkownik | Element wykorzystujący pracę magisterską |
|---|---|---|
| Kontrola kadru i widoczności | Prosta instrukcja ustawienia telefonu | Wstępna ocena jakości obserwacji |
| Pomiar z niepewnością | Wynik oraz jego zakres | Kalibracja po całym pipeline korekty |
| Odmowa wydania pomiaru | Jasny komunikat o brakujących danych | Selektywna estymacja |
| Powód i sugestia ponownego nagrania | Informacja, którą kończynę lub fazę ruchu trzeba lepiej pokazać | Wyjaśnienie źródła niepewności |
| Panel otrzymanych sesji | Oddzielnie wyniki zaakceptowane i wymagające przeglądu | Polityka akceptacji i zapis jej podstaw |

**Pierwsza wersja produktu:** jeden ruch, ustalona instrukcja nagrywania i ograniczona lista wspieranych konfiguracji kamery. Szybka kontrola kadru mogłaby działać na telefonie, natomiast pełna analiza i kalibracja wyniku — po przesłaniu klipu. Nie trzeba na początku zapewniać rekonstrukcji 3D w czasie rzeczywistym.

**Architektura wdrożenia:** aplikacja mobilna, API sesji, usługa inferencji oraz rejestr wersji modelu i odpowiadających im kalibratorów. Aktualizacja estymatora wymagałaby sprawdzenia kalibracji przed objęciem nią nowych pomiarów. Specjalista korzystałby z panelu webowego, a moduł oceny jakości można byłoby udostępnić również jako SDK innym aplikacjom do analizy ruchu.

**Wartość do zweryfikowania przed wdrożeniem:** większy udział nagrań przydatnych do analizy przy akceptowalnej liczbie powtórzeń. Mierzone byłyby błędy zaakceptowanych pomiarów, pokrycie przedziałów w obsługiwanych warunkach, odsetek odmów i skuteczność instrukcji poprawy nagrania. Kalibracja z danych laboratoryjnych nie wystarcza do deklarowania takiej samej jakości w dowolnym mieszkaniu i na dowolnym telefonie.

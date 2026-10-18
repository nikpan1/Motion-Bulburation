# Która dodatkowa obserwacja zmieni ocenę?

**Koncepcja 05 — aktywna estymacja pozy sterowana niepewnością decyzji ergonomicznej.**

Proponowany tytuł: **„Wyjaśnialna estymacja pozy człowieka z biomechaniczną walidacją i aktywnym pozyskiwaniem obserwacji na potrzeby oceny ergonomicznej”**.

> Status: projekt pracy magisterskiej, research do 18.10.2026. Dołączony demonstrator używa celowo uproszczonej skali testowej 0–2, która nie jest RULA ani REBA. Pełna ocena ergonomiczna wymaga odrębnej implementacji i walidacji.

## 1. Kontekst i problem

Mały błąd kąta może przełożyć się na inną kategorię oceny, jeśli pomiar leży blisko progu reguły ergonomicznej. Błąd większy, lecz daleki od progu, może nie zmienić decyzji. Minimalizowanie średniego MPJPE nie rozstrzyga, która obserwacja jest najważniejsza dla konkretnej oceny.

Automatyzacja oceny postawy przy użyciu OpenPose była badana wcześniej [R22](https://www.sciencedirect.com/science/article/pii/S0169814121000822). Istnieją też kontrfaktyczne wyjaśnienia parametrów postawy [R20](https://pmc.ncbi.nlm.nih.gov/articles/PMC10215866/). Proponowana praca koncentruje się na **sprzężeniu zwrotnym do pomiaru**: system wskazuje, który punkt poprawić albo z którego widoku uzyskać dodatkową informację, aby najbardziej ograniczyć niepewność oceny. To odróżnia ją od dashboardu z gotowym wynikiem RULA.

## 2. Cel pracy

Zaprojektować pipeline, który przenosi niepewność pozy na rozkład ocen, a następnie wybiera dodatkową obserwację o największej oczekiwanej wartości. Zbadać, czy ta strategia poprawia trafność oceny i pomiaru przy mniejszej liczbie interwencji człowieka niż losowa korekta lub wybór punktu o najniższym confidence.

H1: propagowanie rozkładu pozy przez reguły ergonomiczne ujawni niestabilne decyzje niewidoczne przy ocenie pojedynczego szkieletu. H2: aktywny wybór obserwacji zmniejszy błąd kategorii szybciej niż wybór na podstawie samej niepewności punktu. H3: wyjaśnienie wskazujące próg, staw i oczekiwaną korzyść pozwoli użytkownikowi skuteczniej poprawić dane wejściowe.

## 3. Motywacja

Ergonomista ma ograniczony czas na przeglądanie nagrań. System powinien pomagać zdecydować, czy wynik jest stabilny, czy wymaga np. widoku bocznego tułowia albo informacji o obciążeniu. Użytkownikiem jest osoba oceniająca stanowisko, nie algorytm samodzielnie orzekający o ryzyku urazu. RULA jest narzędziem przesiewowym i nie daje prawdopodobieństwa przyszłego urazu [R21](https://doi.org/10.1016/0003-6870(93)90080-S).

Koncepcja łączy computer vision, biomechanikę, aktywne pozyskiwanie danych i explainable AI. Ma atrakcyjny demonstrator: użytkownik widzi, dlaczego system prosi o konkretny pomiar i czy ta interwencja rzeczywiście zmniejszyła niepewność.

## 4. Zakres pracy

Jedna wybrana metoda, RULA, i ograniczona rodzina zadań: praca przy blacie, sięganie oraz manipulowanie lekkim przedmiotem. Nie łączymy na starcie RULA, REBA i wielu skal klinicznych. Wariant minimalny używa istniejących nagrań wielowidokowych oraz symulowanej korekty keypointów; rozszerzenie obejmuje pilotaż z ergonomistami.

RULA wymaga informacji, których nie da się wiarygodnie wywnioskować z samego szkieletu: m.in. obciążenia, użycia mięśni i warunków podparcia. Takie pola są podawane przez operatora albo pozostają nieznane. Model 17-stawowy nie wystarcza do pełnej oceny ustawienia nadgarstka. Potrzebny jest detektor dłoni, dodatkowa obserwacja albo zakres możliwych wyników zamiast pozornej pełnej oceny.

## 5. Zastosowana metoda

Estymator zwraca hipotezy pozy; każda przechodzi walidację biomechaniczną. Rozkład kątów wraz z podanymi informacjami kontekstowymi jest przekazywany do deterministycznej implementacji reguł RULA. Wyjściem jest zbiór ocen lub empiryczny rozkład wyników, nie tylko wynik policzony dla średniej pozy. Jeśli hipotezy nie mają skalibrowanych wag, częstości ich wyników nie należy nazywać wiarygodnym prawdopodobieństwem.

```text
P(ocena=r) ≈ suma wag hipotez, dla których RULA(poza, kontekst)=r
wartość(a) = oczekiwana redukcja entropii oceny po obserwacji a
             / koszt obserwacji a
a* = argmax wartość(a)
```

Kandydaci `a`: doprecyzowanie punktu 2D, dodatkowa klatka bez zasłonięcia, drugi widok tej samej chwili lub odpowiedź o obciążeniu. Koszt ma odzwierciedlać czas lub wysiłek operatora. Wartość informacji szacuje się, losując możliwe obserwacje z modelu pomiaru, aktualizując rozkład pozy i ponownie licząc ocenę. Model jakości dodatkowej obserwacji musi zostać skalibrowany; idealna ręczna korekta pozostaje osobnym wariantem oracle.

Kluczowe rozróżnienie: **poprawiamy pomiar, a nie zmieniamy rekonstrukcji tak, żeby otrzymać niższy wynik RULA**. Kryterium ryzyka nie może być funkcją straty wymuszającą „bezpieczniejszą” pozę. Kontrfaktyczne objaśnienie progu mówi, kiedy zmieniłaby się kategoria w modelu; nie jest automatycznie poradą dotyczącą bezpiecznego ruchu człowieka.

## 6. Materiał lub obiekt badań

| Materiał | Rola | Wymagana referencja |
|---|---|---|
| MoVi [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | Wielowidokowa geometria i symulacja uzyskania drugiego widoku | Mocap/siatka, zweryfikowana synchronizacja; brak gotowych pełnych ocen RULA |
| Wybrane zadania z osobnego pilotażu | Właściwa ocena ergonomiczna | Dwa niezależne opisy eksperckie i adjudykacja rozbieżności |
| Syntetyczne kąty blisko progów | Test implementacji reguł i wyboru obserwacji | Dokładnie znane kąty i kontekst |
| Filmy z zasłonięciem nadgarstka/tułowia | Testy ograniczeń pomiaru | Odrębny widok albo oznaczenie „brak referencji” |

Plan pilotażu to 12–20 dorosłych uczestników i 3 zadania, o ile są możliwe zgody i rekrutacja. Jest to projektowana próba, nie policzona moc badania ani dostępny już zbiór. Wielowidokowa rekonstrukcja lub mocap dostarczają referencji geometrycznej; ocena ergonomistów — odniesienia dla skali. Sama zgodność dwóch modeli wizyjnych nie jest ground truth.

Jeżeli nie ma dostępu do ekspertów, zakres kończy się na benchmarku geometrycznym i poprawności reguł; wniosek o użyteczności ergonomicznej pozostaje otwarty. Można wtedy badać aktywny wybór obserwacji dla z góry określonych progów kątowych, lecz trzeba to uczciwie odróżnić od walidacji RULA.

## 7. Najważniejsze wyniki

Docelowo: trafność kategorii przy określonym budżecie dodatkowych obserwacji, stabilność decyzji, czas analizy i zgodność wyjaśnień z rzeczywistą poprawą pomiaru. Nie uzyskano jeszcze wyników eksperymentu z użytkownikami.

**Zmierzone w demonstratorze:** niezależne niepewności dwóch kątów, testowa klasa 0–2 i 8000 próbek Monte Carlo dla każdej z dwóch możliwych obserwacji; ziarno 20261018. Progi 20° i 45° służą wyłącznie przykładowi — nie implementują tabel RULA.

| Miara | Wariant / przed | Wariant / po |
|---|---|---|
| Entropia rozkładu oceny | 1.487 bit | 1.043 bit po pomiarze |
| Oczekiwana informacja / koszt: tułów | 0.372 | Wybrany pomiar |
| Oczekiwana informacja / koszt: ramię | 0.208 | Niewybrany pomiar |

Wybrano pomiar tułowia. Rozkład klas przed pomiarem wynosi 31.1%, 49.3%, 19.5%, a po nim 0.8%, 56.4%, 42.8%. Przykład pokazuje wybór i aktualizację, lecz sam spadek entropii nie dowodzi poprawy trafności. Demonstrator nie jest oceną stanowiska pracy.

Pełne liczby i parametry: [metryki.json](../demo/wyniki/metryki.json); dane do odtworzenia: [dane.npz](../demo/wyniki/dane.npz).

Roboczy cel pracy to zmniejszenie liczby dodatkowych obserwacji potrzebnych do ustalonej trafności o 20% wobec wyboru opartego na confidence. Nie należy zakładać osiągnięcia tego wyniku. Gdy metoda aktywna nie poprawi trafności, istotnym rezultatem będzie wskazanie, czy przyczyną jest błędny model pomiaru, reguł czy kosztu interwencji.

## 8. Wniosek lub wkład pracy

Proponowany wkład to zamknięcie pętli między estymacją pozy a decyzją: model wyjaśnia, czego nie wie, pozyskuje najbardziej użyteczną obserwację i sprawdza efekt. Nowość należy formułować jako test konkretnej strategii wartości informacji po walidacji biomechanicznej, nie jako pierwsze połączenie XAI i ergonomii. Wkład praktyczny to narzędzie oszczędzające pracę operatora bez maskowania brakujących danych.

## 9. Architektura i uruchamialny pipeline

![Pipeline: wideo i kontekst zadania → hipotezy pozy → biomechanika → rozkład ocen → wybór obserwacji → aktualizacja punktów i ponowna estymacja.](../wizualizacje/pipeline.svg)

| Moduł | Interfejs | Plan implementacji |
|---|---|---|
| Estymator | Film → punkty ciała i dłoni z maską | Gotowy model, cache predykcji |
| Biomechanika | Punkty → hipotezy kątów | Lokalna anatomia i kontrola zakresów, bez narzucania niższej oceny |
| Kontekst | Formularz → obciążenie/podparcie/pozostałe pola | Jawny stan „nieznane” |
| Silnik reguł | Hipotezy + kontekst → oceny | Deterministyczna, przetestowana implementacja RULA |
| Planer | Kandydaci pomiaru → oczekiwana korzyść i koszt | Monte Carlo, mała liczba akcji |
| Aktualizacja | Nowa obserwacja → nowa poza i ocena | Ponowne uruchomienie odpowiednich etapów |
| Raport | Ślad decyzji i pomiarów | Utrwala powód, oczekiwaną i rzeczywistą zmianę |

Interfejs użytkownika pokazuje: obraz z zaznaczonym punktem, przedział kąta, próg reguły, brakujące informacje i jedną zalecaną czynność pomiarową. Przykład komunikatu: „Niepewność tułowia obejmuje dwa zakresy reguły; ujęcie boczne może rozstrzygnąć ocenę”. Liczby i przewidywana korzyść pochodzą z obliczeń; tekst może być generowany szablonowo, bez modelu językowego.

**Działający demonstrator** rozważa dwa niepewne kąty i dwa możliwe pomiary. Oblicza wartość informacji i aktualizuje rozkład skali testowej. Nie zawiera tabel RULA, estymacji dłoni, nagrań ani interfejsu rejestracji nowego widoku. Te elementy stanowią konkretne zadania przyszłej implementacji.

Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](../demo/demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](../demo/uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.

Specyfikacja CLI przyszłej aplikacji:

```text
python -m biopose assess --video task.mp4 --context task.json
python -m biopose select-observation --budget-seconds 15
python -m biopose update --annotation correction.json
python -m biopose evaluate-active --policies random,confidence,value
```

## 10. Eksperymenty i ewaluacja wyjaśnialności

Polityki porównawcze: brak interwencji; losowy punkt; najmniejsze confidence; największa wariancja kąta; bliskość progu; proponowana wartość informacji; oracle. Koszt i liczba dostępnych widoków muszą być jednakowe. Drugi widok pochodzi z tej samej chwili — powtórzenie ruchu w innym czasie jest innym pomiarem i wymaga osobnej oceny.

Metryki: MAE kątów, MPJPE jako miara pomocnicza, trafność i ważona kappa kategorii, macierz pomyłek, liczba interwencji, czas użytkownika, entropia oceny i błąd kalibracji tam, gdzie rozkład jest probabilistycznie uzasadniony. Wyniki podaje się osobno dla obserwacji bliskich progom i dalekich od nich. Niepewność kontekstu raportuje się odrębnie od niepewności pozy.

Test wyjaśnienia polega na wykonaniu proponowanej obserwacji i pomiarze faktycznej redukcji niepewności oraz błędu. Kontrola negatywna wykonuje pomiar innego punktu. W pilotażu z 6–10 oceniającymi stosuje się losową kolejność i te same zadania w warunkach z wyjaśnieniem i bez; mierzy się poprawność i czas, nie tylko deklarowaną satysfakcję. Analiza nie traktuje wielu klatek jednego uczestnika jako niezależnej próby.

## 11. Wykonalność, ryzyka i plan

24 tygodnie: 1–3 specyfikacja RULA i wybór danych; 4–7 geometria i kontekst; 8–11 propagacja niepewności; 12–15 aktywny wybór; 16–20 eksperymenty; 21–24 redakcja. Wstępne założenie sprzętowe: jedna GPU 12–24 GB do inferencji i CPU do reguł oraz Monte Carlo. Nie jest potrzebny trening dużego modelu od zera.

Największe ryzyko stanowi niedostateczna obserwowalność dłoni i brak kontekstu obciążenia. Rozwiązaniem jest jawne ograniczenie zakresu oceny, a nie domyślne ustawienie wszystkich braków na zero. Drugie ryzyko to optymistyczny model nowego pomiaru: eksperyment musi uwzględniać błędy ręcznej anotacji. Wariant minimalny testuje aktywną korektę punktów na zarejestrowanych widokach i nie wymaga budowy systemu online.

**Omówienie w 60 sekund:** „Zamiast jednego wyniku ergonomicznego liczę, jak zmienia się ocena przy niepewnej pozie. Następnie wybieram dodatkowy pomiar, który najbardziej pomoże rozstrzygnąć wynik. Wyjaśnienie wskazuje staw i próg reguły, a użytkownik poprawia obserwację. Sprawdzę, czy to daje trafniejsze oceny przy mniejszej liczbie interwencji niż poprawianie punktów o najniższym confidence”.

## Wizualizacja wykonanego demonstratora

![Dane syntetyczne: wykres mechanizmu i jego ograniczeń. Wszystkie kluczowe liczby oraz interpretację podano również w sekcji „Najważniejsze wyniki”.](../demo/wyniki/eksperyment.svg)

Wykres został wygenerowany z dołączonego kodu. Wszystkie dane wejściowe do odtworzenia znajdują się w `demo/wyniki/dane.npz`.

## Literatura i źródła

Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: 18.10.2026. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.

- **R06.** Zhang, Carlone (2025). [CUPS: Improving Human Pose-Shape Estimators with Conformalized Deep Uncertainty](https://proceedings.mlr.press/v267/zhang25g.html). ICML / PMLR 267. Status: publikacja konferencyjna; oficjalny abstrakt, pomocniczo tekst arXiv v1.

- **R13.** Ghorbani i in. (2021). [MoVi: A large multi-purpose human motion and video dataset](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157). PLOS ONE 16(6):e0253157. Status: artykuł recenzowany; strona danych i narzędzi.

- **R18.** Angelopoulos, Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511). arXiv:2107.07511; rewizja 2022. Status: praca metodologiczna; abstrakt i opis zakresu.

- **R20.** Dindorf, Ludwig, Simon, Becker, Fröhlich (2023). [Machine Learning and Explainable Artificial Intelligence Using Counterfactual Explanations for Evaluating Posture Parameters](https://pmc.ncbi.nlm.nih.gov/articles/PMC10215866/). Bioengineering 10(5):511. Status: odczyt indeksowanej treści; ponowne otwarcie zablokowane CAPTCHA.

- **R21.** McAtamney, Corlett (1993). [RULA: a survey method for the investigation of work-related upper limb disorders](https://doi.org/10.1016/0003-6870(93)90080-S). Applied Ergonomics 24(2):91–99. Status: pierwotna publikacja; rekord wydawcy/PubMed.

- **R22.** Kim, Sung, Saakes, Huang, Xiong (2021). [Ergonomic postural assessment using a new open-source human pose estimation technology (OpenPose)](https://www.sciencedirect.com/science/article/pii/S0169814121000822). International Journal of Industrial Ergonomics. Status: abstrakt wydawcy.

- **R24.** Eghbalian, Desai (2026). [Pose-to-Biomechanics: Bridging 3D Human Pose Estimation and Biomechanical Attribute Prediction](https://arxiv.org/abs/2607.08725). arXiv:2607.08725v1, 9 lipca. Status: preprint; abstrakt.

## 12. Przykładowe zastosowanie produkcyjne — ErgoFocus

**Aplikacja wspierająca audyt ergonomiczny stanowisk pracy**, przeznaczona dla ergonomistów i zespołów BHP. ErgoFocus to nazwa robocza produktu. Jej zadaniem byłoby wskazywanie, których dodatkowych obserwacji lub informacji potrzeba do rozstrzygnięcia oceny, aby ograniczyć czas poświęcany na ręczne sprawdzanie całego nagrania.

### Przykładowy scenariusz użycia

Ergonomista wgrywa film pracy przy stanowisku montażowym i uzupełnia informacje o obciążeniu oraz sposobie wykonywania zadania. Aplikacja zaznacza fragment, w którym niepewność kąta tułowia obejmuje dwa zakresy reguły oceny. Zamiast prosić o poprawienie wszystkich punktów, wskazuje jedną czynność: sprawdzenie położenia tułowia w drugim, zsynchronizowanym widoku. Po dołączeniu obserwacji ponownie wyznacza pozę i pokazuje, czy zakres możliwych ocen się zawęził.

Jeśli brakuje informacji o obciążeniu, bardziej użyteczne może być pytanie do operatora niż dodatkowy widok. Jeśli nie ma drugiej kamery, aplikacja może zaproponować ręczną korektę punktów zapisanej klatki. Powtórzenie zadania w późniejszym czasie traktowane byłoby jako osobna próba, a nie identyczna poza z innego kierunku.

### Najważniejsze funkcje produktu

| Funkcja | Korzyść dla ergonomisty | Element wykorzystujący pracę magisterską |
|---|---|---|
| Ocena z jawnymi brakami danych | Wiadomo, które fragmenty można już interpretować | Propagacja niepewności i kontekstu |
| Priorytetyzacja fragmentów nagrania | Uwaga trafia do miejsc mogących zmienić ocenę | Analiza wrażliwości reguł na pozę |
| Jedna zalecana obserwacja lub odpowiedź | Mniejszy koszt uzupełniania danych | Wybór według wartości informacji |
| Wyjaśnienie progu i stawu | Użytkownik rozumie powód prośby | Wyjaśnialność decyzji o pomiarze |
| Raport audytu z historią uzupełnień | Możliwość odtworzenia podstaw końcowej oceny | Zapis kolejnych obserwacji i wyników |

**Pierwsza wersja produktu:** panel webowy dla kilku zadań przy stanowisku roboczym, z jedną zaimplementowaną skalą RULA. Operator wprowadzałby informacje niewidoczne w obrazie, a system obsługiwałby ręczną korektę punktu i wybór spośród wcześniej zapisanych, zsynchronizowanych widoków. Dla niewidocznego nadgarstka aplikacja wskazywałaby brak danych lub zakres możliwych ocen.

**Architektura wdrożenia:** rejestr stanowisk i zadań, magazyn nagrań, usługa estymacji ciała i dłoni, silnik reguł RULA oraz planer dodatkowych obserwacji. Interfejs prezentowałby porównanie wyniku przed i po uzupełnieniu danych. Zmiana reguł lub modelu byłaby wersjonowana, aby wcześniejsze raporty zachowały swoje podstawy. Produkt mógłby działać jako usługa dla zespołów audytowych albo na serwerze przedsiębiorstwa.

**Wartość do zweryfikowania przed wdrożeniem:** krótsza ocena stanowiska przy porównywalnej lub lepszej zgodności z oceną referencyjną. Należałoby mierzyć czas, liczbę pytań i korekt oraz trafność końcowej kategorii. Zmniejszenie niepewności jest celem pośrednim — nie wystarcza, jeśli wynik staje się pewniejszy, ale błędny. Aplikacja wspierałaby ocenę przesiewową, a końcowe zalecenia dotyczące organizacji pracy zatwierdzałby ergonomista.

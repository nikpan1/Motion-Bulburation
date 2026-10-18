# Co naprawdę wynika z kontaktu stopy z podłożem?

**Koncepcja 04 — wyjaśnialna rekonstrukcja trajektorii 3D z niepewnymi ograniczeniami kontaktu.**

Proponowany tytuł: **„Odporna i wyjaśnialna rekonstrukcja globalnej pozy człowieka z niepewnym modelem kontaktu stóp z podłożem”**.

> Status: projekt pracy magisterskiej, stan źródeł 18.10.2026. Wykonano demonstrację syntetycznej optymalizacji trajektorii stopy. Pełna rekonstrukcja z RGB i ewaluacja na danych rzeczywistych pozostają do wykonania.

## 1. Kontekst i problem

Szkielet może wyglądać poprawnie względem miednicy, a jednocześnie ślizgać się po ziemi, zapadać w podłogę lub dryfować w scenie. Ograniczenie „stopa w podporze powinna być nieruchoma” pomaga ustalić ruch globalny, ale błędne rozpoznanie kontaktu może zatrzymać stopę w fazie wymachu i zniekształcić trajektorię całego ciała.

WHAM już wykorzystuje kontakt w rekonstrukcji globalnego ruchu [R09](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html). PhysPT łączy rekonstrukcję z modelowaniem fizycznym [R10](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_PhysPT_Physics-aware_Pretrained_Transformer_for_Estimating_Human_Dynamics_from_Monocular_CVPR_2024_paper.html), a OpenCap Monocular optymalizuje biomechanikę na bazie monocularnego estymatora [R05](https://arxiv.org/html/2603.24733v1). **Nowy problem nie brzmi więc „dodać fizykę”, lecz „jak uwzględnić niepewność i możliwą błędność warunku fizycznego oraz wyjaśnić jego wpływ?”.**

## 2. Cel pracy

Opracować moduł korekty trajektorii, który traktuje kontakt jako zmienną niepewną, a nie bezwzględny fakt. Zmierzyć kompromis między poślizgiem, zgodnością z obserwacją i błędem ruchu globalnego. System ma zwracać także odpowiedź: „ten odcinek trajektorii zależy silnie od założenia o kontakcie lewej stopy”.

H1: miękkie wagi kontaktu obniżą błąd rekonstrukcji przy celowo zakłóconych etykietach kontaktu względem twardego progu. H2: wykrywanie konfliktu kontakt–obserwacja ochroni fazę wymachu i fragmenty z zasłoniętymi stopami. H3: interwencje w kontakt i orientację podłoża pozwolą wskazać główne źródła błędnej korekty.

## 3. Motywacja

Analiza długości kroku, przemieszczania miednicy i stabilności wymaga spójnego układu świata. Dla animacji poślizg jest wadą wizualną; dla analizy ruchu może oznaczać błędny pomiar. Warto wiedzieć, czy globalną trajektorię wyznacza rzeczywisty sygnał z obrazu, czy założenie o podporze. Beneficjentami są twórcy markerless motion capture, badacze chodu i systemów interakcji człowieka ze sceną.

## 4. Zakres pracy

Wariant podstawowy: chód po płaskiej nieruchomej podłodze, jedna osoba, kamera statyczna i znana orientacja podłoża. Rozszerzenia: niewielki błąd kalibracji podłoża, kamera ruchoma, schody. Bieżnia, ślizganie zamierzone, taniec, podpory dłoni i kontakt z ruchomym obiektem pozostają poza zakresem podstawowym, ponieważ nieruchoma stopa w świecie nie jest tam poprawnym założeniem.

Kontakt modeluje się oddzielnie dla pięty i przodostopia, jeśli reprezentacja dostarcza tych punktów. Cała stopa nie jest nieruchoma przez pełny okres podporu: występuje przetaczanie i obrót. Model minimalny stosuje krótsze odcinki stabilnego podparcia. Nie szacuje sił reakcji podłoża na podstawie samego binary contact.

## 5. Zastosowana metoda

Poza bazowa dostarcza pozycji lokalnych, orientacji i trajektorii miednicy. Dodatkowy predyktor wyznacza prawdopodobieństwo kontaktu, korzystając z wysokości, prędkości stopy, cech obrazu i fazy ruchu. Wagi kalibruje się na danych rozwojowych, bez referencji testowej.

```text
E = E_obraz + λ_p E_poza + λ_t E_regularność
  + Σ(t,f) p_kontakt(t,f) × ρ(prędkość_punktu_stopy_w_świecie)
  + λ_z E_penetracja + λ_g E_niezgodność_z_podłożem
```

`ρ` jest funkcją odporną, np. Hubera. Jednostki, czas między klatkami i skala są jawne. Ograniczenia prędkości w układzie kamery ruchomej nie są równoważne ograniczeniom w układzie świata. Dla ruchomej kamery konieczna jest estymacja jej ruchu lub odrębny benchmark; nie wystarczy skopiowanie solvera z kamery statycznej.

Strategia „miękka” nie oznacza automatycznej poprawności. Prawdopodobieństwa mogą być źle skalibrowane, a błędna wysokość podłoża tworzyć systematyczny konflikt. Dlatego porównuje się wagi surowe, kalibrowane i ograniczane przez niezależny sygnał jakości. Należy unikać zapętlenia: jeśli kontakt jest rozpoznawany z już skorygowanej prędkości, solver może sam wytworzyć potwierdzenie własnego założenia.

Wyjaśnienie: ponowne rozwiązanie z wyłączonym kontaktem jednej stopy, przesuniętym początkiem podporu i zmienioną płaszczyzną podłoża. Raportuje się różnicę trajektorii miednicy i kończyn oraz zmianę błędu reprojekcji. Nie interpretuje się tego jako przyczynowego modelu sił w ludzkim ciele.

## 6. Materiał lub obiekt badań

| Zbiór | Zastosowanie | Ważne ograniczenie |
|---|---|---|
| MoVi [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | Wideo i referencja ruchu, sceny kontrolowane | Sprawdzić dostępne punkty stopy i kalibrację każdej kamery |
| OpenCap [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | Wybrane zadania i referencje biomechaniczne | Nie zakładać zgodności definicji kontaktu między systemami |
| 3DPW [R15](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html) | Testy trajektorii i kamery w warunkach naturalnych | Ocena bez globalnego dopasowania skali i obrotu dla metryk świata |
| AddBiomechanics [R16](https://arxiv.org/abs/2406.18537) | Osobny eksperyment kinematyka–kontakt z pomiarem sił | Brak gwarancji sparowanego wideo; nie jest podstawowym zbiorem RGB |

W AddBiomechanics można badać etykietę kontaktu wynikającą z progu siły, ale trzeba sprawdzić kompletność rejestracji platform i kroki poza nimi. Próg np. 20 N jest ustawieniem protokołu do analizy czułości, a nie uniwersalną definicją. Wideo, mocap i siły muszą mieć zgodną synchronizację. Wariant z etykietą kontaktu z referencji jest „oracle” i służy do oszacowania górnego pułapu, nie do końcowego testu systemu wizyjnego.

## 7. Najważniejsze wyniki

Przyszłe wyniki obejmą krzywe zależności błędu trajektorii od odsetka błędnych kontaktów, porównanie stabilności stóp i jakości wymachu oraz analizę czułości na podłoże. Obecnie dostępny jest następujący eksperyment syntetyczny.

**Zmierzone w demonstratorze:** 180 klatek przy 30 FPS, jedna współrzędna stopy i celowo fałszywy kontakt w sześciu klatkach wymachu; ziarno 20261018. Wysokość stopy użyta przez wariant miękki jest znana z generatora.

| Miara | Wariant / przed | Wariant / po |
|---|---|---|
| Prędkość stopy w prawdziwej fazie podporu | 8.14 mm/s — twardy kontakt | 8.70 mm/s — miękki |
| RMSE w prawdziwej fazie wymachu | 30.28 mm | 26.75 mm |
| Globalny RMSE całej trajektorii | 27.17 mm — wejście | 24.00 mm — miękki |

Surowa trajektoria ma poślizg 500.74 mm/s: różniczkowanie dodanego szumu silnie powiększa tę miarę. Jej RMSE wymachu wynosi 27.94 mm. Twardy kontakt daje nieco mniejszy poślizg niż miękki, lecz większy błąd wymachu niż wejście. Nie należy przedstawiać tego eksperymentu jako pełnej symulacji dynamiki człowieka.

Pełne liczby i parametry: [metryki.json](../demo/wyniki/metryki.json); dane do odtworzenia: [dane.npz](../demo/wyniki/dane.npz).

Roboczy cel: uzyskać lepszy kompromis globalny RMSE–poślizg niż model twardego kontaktu przy tych samych obserwacjach. Nie wystarczy minimalizować poślizg — całkowicie nieruchoma stopa miałaby świetny taki wynik, nawet podczas wymachu. Kryterium sukcesu powinno obejmować np. 15% redukcji błędu globalnego w warunkach uszkodzonych kontaktów bez pogorszenia wymachu ponad ustaloną tolerancję. Są to progi projektowe do zamrożenia po pilotażu.

## 8. Wniosek lub wkład pracy

Potencjalnym wkładem jest metoda odpornego wykorzystania kontaktu wraz z audytem jego wpływu, testowana także na błędnych warunkach fizycznych. Praca może pokazać, że fizycznie wiarygodny wynik wcale nie musi być zgodny z obrazem i referencją. Najciekawszy artefakt to benchmark kontrolowanych błędów kontaktu i podłoża, uzupełniony o wyjaśnienia na poziomie stopy i odcinka czasu.

## 9. Architektura i uruchamialny pipeline

![Pipeline: film i podłoże → poza lokalna i trajektoria → prawdopodobieństwa kontaktu → optymalizacja globalna → interwencje → poza świata i diagnostyka.](../wizualizacje/pipeline.svg)

| Moduł | Kontrakt | Plan implementacji |
|---|---|---|
| Rekonstrukcja bazowa | Wideo → lokalna poza + root + kamera | Zamrożony WHAM jako kandydat [R09](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html) |
| Podłoże | Kalibracja → normalna i offset płaszczyzny | Znana płaszczyzna w MVP, estymowana w rozszerzeniu |
| Kontakt | Cechy i punkty stóp → `[T,4]` | Pięta/przodostopie obu nóg, maska widoczności |
| Solver | Poza, kamera, kontakty → ruch globalny | PyTorch/SciPy, optymalizacja okien z nakładaniem |
| Audyt | Interwencje → przesunięcia i konflikty | Kontakt on/off, błąd podłoża, przesunięcie czasowe |
| Eksport | Metry i sekundy → trajektorie i raport | Jednostki i układ świata zapisane w JSON |

Okna muszą mieć wspólne warunki brzegowe. Łączenie okien sprawdza się pod kątem skoków trajektorii. Artefakty cache oddzielają koszt estymatora od kosztu solvera. Brak skali metrycznej oznacza ograniczenie części miar; nie kompensuje się go dopasowaniem do referencji bez oznaczenia eksperymentu jako wariantu wyrównanego.

**Demonstrator uruchomiony w pakiecie** rozwiązuje ważone liniowe wygładzanie jednej współrzędnej stopy. Zawiera świadomie błędny kontakt podczas wymachu; wariant miękki korzysta z syntetycznie znanej wysokości stopy. Nie rekonstruuje miednicy, orientacji kamery, pełnej stopy ani sił. Demonstruje kompromis mechanizmu, a nie skuteczność WHAM lub przyszłej metody.

Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](../demo/demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](../demo/uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.

Specyfikacja przyszłego CLI:

```text
python -m biopose reconstruct-world --video walk.mp4 --camera camera.json
python -m biopose refine-contact --mode soft --ground ground.json
python -m biopose intervene --contact left_heel --shift-ms 100
python -m biopose evaluate-world --metrics trajectory,slip,swing,penetration
```

## 10. Eksperymenty i kryteria oceny

Baselines: brak kontaktu, próg twardy, prawdopodobieństwa bez kalibracji, wariant kalibrowany, wariant odporny na konflikt, oracle contact. Te same trajektorie wejściowe i liczba iteracji albo jawny pomiar różnicy kosztu.

Testy zakłóceń: 0%, 5%, 10%, 20% błędnych etykiet oraz zwarte bloki błędów zamiast tylko niezależnych odwróceń. Osobno przesunięcie etykiet w czasie oraz nachylenie płaszczyzny o 1°, 3° i 5°. Parametry nie oznaczają częstości takich błędów w praktyce; to zaprojektowany stress test.

Metryki: błąd trajektorii root w metrach, MPJPE w świecie, błąd punktów stopy, prędkość punktu kontaktu w mm/s, penetracja w mm, błąd długości kroku, RMSE podczas wymachu, F1 i Brier score kontaktu. Miary należy liczyć również wobec prawdziwych faz, nie wyłącznie faz przewidzianych przez model. Inaczej metoda może „poprawić” poślizg, usuwając trudne klatki z etykiety podporu.

Wierność wyjaśnień: wykrycie celowo uszkodzonej stopy, znaku błędu podłoża i czasu przesunięcia kontaktu. Kontrola negatywna zmienia nieaktywny kontakt. Powtarzalność ocenia się przy zmianie inicjalizacji solvera. Przedziały ufności po osobach/sekwencjach; wniosek o świecie opiera się na metrykach bez Prokrustesa, ponieważ dopasowanie może ukryć dryf.

## 11. Wykonalność i ryzyka

24 tygodnie: 1–4 uruchomienie baseline’u i układów współrzędnych; 5–8 kontakt i podłoże; 9–12 solver; 13–17 stress testy; 18–20 wyjaśnienia; 21–24 redakcja. Szacunkowy sprzęt: jedna GPU 16–24 GB, 32 GB RAM, cache lokalnych predykcji. Praktyczne wymagania checkpointu muszą zostać zmierzone w pierwszym pilotażu.

Największe ryzyko to zbyt szeroki zakres: równoczesne rozwiązywanie ruchu kamery, skali, sił i kontaktu. Wersja minimalna świadomie zakłada statyczną kamerę i znane podłoże. Jeśli kontakt stopy nie jest dostatecznie obserwowalny, system zgłasza brak wiarygodnego ograniczenia zamiast dopasowywać „poprawne” chodzenie za wszelką cenę.

**Omówienie w 60 sekund:** „Kontakt z ziemią jest przydatny, ale sam może być błędnie rozpoznany. Zbuduję moduł, który waży ten warunek i pokazuje jego wpływ na globalną trajektorię. Sprawdzę nie tylko poślizg stóp, lecz także wymach, dryf i zgodność z obrazem. Kluczowy eksperyment celowo poda błędny kontakt i zmierzy, czy system potrafi ograniczyć szkodę i wyjaśnić jej źródło”.

## Wizualizacja wykonanego demonstratora

![Dane syntetyczne: wykres mechanizmu i jego ograniczeń. Wszystkie kluczowe liczby oraz interpretację podano również w sekcji „Najważniejsze wyniki”.](../demo/wyniki/eksperyment.svg)

Wykres został wygenerowany z dołączonego kodu. Wszystkie dane wejściowe do odtworzenia znajdują się w `demo/wyniki/dane.npz`.

## Literatura i źródła

Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: 18.10.2026. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.

- **R04.** Uhlrich i in. (2023). [OpenCap: Human movement dynamics from smartphone videos](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462). PLOS Computational Biology. Status: artykuł recenzowany; tekst, metoda, dostępność danych.

- **R05.** Gilon, Miller, Uhlrich (2026). [OpenCap Monocular: 3D Human Kinematics and Musculoskeletal Dynamics from a Single Smartphone Video](https://arxiv.org/html/2603.24733v1). arXiv:2603.24733v1, 25 marca. Status: preprint; abstrakt oraz wybrane sekcje metody i wyników.

- **R09.** Shin, Kim, Halilaj, Black (2024). [WHAM: Reconstructing World-grounded Humans with Accurate 3D Motion](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html). CVPR. Status: publikacja konferencyjna; abstrakt i oficjalne repozytorium.

- **R10.** Zhang, Kephart, Cui, Ji (2024). [PhysPT: Physics-aware Pretrained Transformer for Estimating Human Dynamics from Monocular Videos](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_PhysPT_Physics-aware_Pretrained_Transformer_for_Estimating_Human_Dynamics_from_Monocular_CVPR_2024_paper.html). CVPR. Status: publikacja konferencyjna; indeks CVF/PDF, strona HTML zwróciła 403.

- **R13.** Ghorbani i in. (2021). [MoVi: A large multi-purpose human motion and video dataset](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157). PLOS ONE 16(6):e0253157. Status: artykuł recenzowany; strona danych i narzędzi.

- **R15.** von Marcard i in. (2018). [Recovering Accurate 3D Human Pose in the Wild Using IMUs and a Moving Camera / 3DPW](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html). ECCV / oficjalny protokół. Status: oficjalny protokół i licencja.

- **R16.** Werling i in. (2024). [AddBiomechanics Dataset: Capturing the Physics of Human Motion at Scale](https://arxiv.org/abs/2406.18537). ECCV / arXiv:2406.18537. Status: publikacja i oficjalna dokumentacja danych.

- **R17.** Werling i in. (2023). [AddBiomechanics: Automating model scaling, inverse kinematics, and inverse dynamics from human motion data through sequential optimization](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0295152). PLOS ONE. Status: artykuł recenzowany; tekst i FAQ projektu.

- **R28.** Seth i in. (2018). [OpenSim: Simulating musculoskeletal dynamics and neuromuscular control to study human and animal movement](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006223). PLOS Computational Biology. Status: artykuł recenzowany; oficjalny tekst.

## 12. Przykładowe zastosowanie produkcyjne — GroundedMotion Studio

**Aplikacja do przygotowywania animacji postaci 3D na podstawie nagrań wideo**, adresowana do animatorów, małych studiów gier i zespołów tworzących wizualizacje. GroundedMotion Studio to nazwa robocza. Produkt wykorzystywałby niepewny model kontaktu do ograniczania poślizgu stóp i dryfu postaci, dając animatorowi możliwość sprawdzenia oraz poprawienia błędnie rozpoznanego podporu.

### Przykładowy scenariusz użycia

Animator importuje film osoby idącej po płaskiej podłodze. Aplikacja odtwarza ruch i pokazuje postać w scenie 3D. Na osi czasu zaznacza okresy kontaktu pięty i przodostopia oraz miejsca, w których są one niepewne. W jednym fragmencie noga została błędnie „przyklejona” do ziemi. Animator widzi, że wymuszenie kontaktu ograniczyło wymach, wyłącza ten warunek dla wskazanego odcinka i ponawia korektę. Po zaakceptowaniu ruchu przenosi animację na docelowy szkielet postaci.

### Najważniejsze funkcje produktu

| Funkcja | Co daje animatorowi | Element wykorzystujący pracę magisterską |
|---|---|---|
| Rekonstrukcja w układzie sceny | Ruch postaci z trajektorią globalną | Estymacja pozy i ruchu root |
| Oś kontaktów stóp | Możliwość edycji podporu i wymachu | Predykcja kontaktu z niepewnością |
| Suwak siły ograniczenia | Kontrola kompromisu między stabilnością i zgodnością z nagraniem | Miękkie warunki kontaktu |
| Podgląd „z kontaktem / bez” | Wyjaśnienie źródła problemu w animacji | Interwencje w solver |
| Eksport ruchu | Użycie wyniku w narzędziu animacyjnym | Adapter do docelowego szkieletu i formatu |

**Pierwsza wersja produktu:** lokalna aplikacja lub panel przeglądarkowy współpracujący z lokalnym procesem obliczeniowym. Obsługiwałaby chód jednej osoby ze statycznej kamery, ręczne wskazanie podłoża i przetwarzanie offline. Eksport można byłoby ograniczyć do jednego zdefiniowanego szkieletu i formatu BVH lub glTF. Wariant dla kamery ruchomej i schodów byłby osobnym rozszerzeniem.

**Architektura wdrożenia:** import filmu, estymator ruchu, edytowalny model podłoża, moduł kontaktu, solver trajektorii i podgląd 3D. Wynik rekonstrukcji byłby przechowywany oddzielnie od animacji po przeniesieniu na inną postać. Zmiana długości nóg docelowej postaci może ponownie wywołać poślizg, dlatego po retargetingu potrzebny byłby dodatkowy etap kontroli kontaktu. Użytkownik mógłby wracać do wcześniejszej wersji każdego etapu.

**Wartość do zweryfikowania przed wdrożeniem:** mniej ręcznej pracy przy poprawianiu animacji. Mierzone byłyby czas edycji jednego klipu, liczba poprawek kontaktu, poślizg oraz zgodność fazy wymachu z nagraniem. Płynny i stabilny ruch nie wystarcza, jeśli postać wykonuje inny krok niż nagrana osoba. W tym zastosowaniu nie trzeba deklarować dokładności klinicznej ani odtwarzać sił mięśniowych; najważniejsza jest użyteczność rekonstrukcji dla animatora.

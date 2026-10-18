# 10. IntentCoach — uczenie tego, co trener uważa za istotne

**Proponowany temat:** „Adaptacja generycznego modelu porównania ćwiczeń do intencji demonstratora przez aktywne uczenie preferencji i wyjaśnialne priorytety korekty”.

**Istota pomysłu:** pojedynczy wzorzec nie mówi, które różnice można tolerować. Trener udostępnia film, a system opcjonalnie prosi go o kilka prostych porównań: „które z tych dwóch wykonań lepiej realizuje cel?”. Z odpowiedzi uczy się priorytetów, zamiast wymagać programowania progów dla danego ćwiczenia.

> Status: koncepcja z działającą symulacją aktywnego uczenia preferencji. Demonstrator korzysta z syntetycznego respondenta, nie z ocen prawdziwych trenerów. Tryb podstawowy nadal wymaga tylko referencji i wykonania; dodatkowe porównania są kosztem adaptacji, który trzeba jawnie zmierzyć.

## 1. Kontekst i problem

Dwa identycznie wyglądające ćwiczenia mogą mieć różne cele. W jednej sesji trener kładzie nacisk na płynność i tempo, w innej na zakres ruchu, a w kolejnej dopuszcza ograniczenie wynikające z indywidualnego planu. Sam film referencyjny jest przykładem realizacji celu, ale nie opisuje całego zbioru akceptowalnych wykonań.

System porównujący wszystkie współrzędne z równymi wagami przypisuje znaczenie przypadkowym szczegółom demonstracji. System oparty wyłącznie na opisie językowym może źle zrozumieć zalecenie. Proponowana praca bada, czy niewielka liczba konkretnych porównań wideo pozwoli wyuczyć **funkcję ważności różnic**, której działanie da się wyjaśnić.

Uczenie z preferencji między trajektoriami ma ugruntowaną podstawę metodologiczną [S17](https://papers.nips.cc/paper/7017-deep-reinforcement-learning). Nowością nie byłaby sama regresja preferencji, lecz oszczędna adaptacja oceny par ćwiczeń, transfer do nowego zadania i kontrola wierności wyjaśnienia priorytetów.

## 2. Cel pracy

Zbudować model porównania warunkowany referencją i niewielkim kontekstem intencji trenera. Model bazowy uczy się na wielu zadaniach; przy nowym ćwiczeniu nie trenuje się całej sieci od zera. Adaptowany jest mały zestaw parametrów ważności lub adapter, z zachowaniem niepewności wynikającej z małej liczby odpowiedzi.

**H1:** aktywnie wybrane porównania osiągną tę samą zgodność z ocenami trenera przy mniejszej liczbie pytań niż dobór losowy. **H2:** jawne modelowanie priorytetów zmniejszy liczbę uwag sprzecznych z intencją trenera względem modelu populacyjnego. **H3:** krótkie uzasadnienie pokaże, które różnice wpłynęły na ranking, bez ujawniania przypadkowych korelacji z osobą lub kamerą.

Budżety ocenia się oddzielnie: 0, 3, 6, 12 i 20 odpowiedzi. Nie zakłada się z góry, że 3–5 pytań wystarczy dla dowolnego ćwiczenia. Liczba pytań, czas ich obsługi i poziom zgodności są wspólnym wynikiem pracy.

## 3. Motywacja

To kierunek dla produktu, w którym trener ma zachować kontrolę nad znaczeniem feedbacku. Zamiast ręcznie ustawiać dziesiątki progów, wskazuje na rzeczywistych przykładach, co jest ważniejsze. Ta forma konfiguracji jest bliższa sposobowi pracy specjalisty niż wpisywanie wartości granicznych dla stawów.

Dla badacza interesująca jest rozbieżność między ekspertami. Nie zawsze istnieje jeden prawdziwy ranking wszystkich wykonań. System powinien modelować preferencje konkretnego zadania, umieć przyjąć odpowiedź „równoważne” albo „nie mogę ocenić” i odróżnić zgodność z trenerem od obiektywnego bezpieczeństwa ruchu.

## 4. Zakres pracy

MVP przyjmuje wzorzec i nagrania użytkowników, oblicza wspólne cechy różnic, a następnie uczy niewielki model preferencji. W wariancie bez pytań podaje opis różnic z ostrożną oceną istotności. W wariancie adaptowanym pokazuje jedną priorytetową uwagę zgodną z poznanym kontekstem.

Pytania są kierowane do trenera konfigurującego ćwiczenie, nie do pacjenta przy każdym powtórzeniu. Zestaw ocen dla jednej intencji może być współdzielony przez kolejne sesje, o ile warunki zastosowania pozostają zgodne. Zmiana celu tworzy nową wersję konfiguracji.

Praca nie musi implementować uczenia przez wzmacnianie. Wystarczy model rankingowy i aktywny dobór par. Nie powstaje zestaw reguł „dla ćwiczenia A liczy się kąt B”; znaczenie różnic jest estymowane z odpowiedzi. Również wykrywanie różnic nie może w pełnym systemie polegać wyłącznie na trzech ręcznie wpisanych cechach użytych w małej symulacji.

## 5. Zastosowana metoda

Encoder porównawczy przetwarza referencję i wykonanie do reprezentacji lokalnych rozbieżności. W interpretowalnym wariancie cechy są pojęciami ruchowymi z regionem i fazą, analogicznie do idei wąskiego gardła pojęciowego [S09](https://proceedings.mlr.press/v119/koh20a.html). Następnie mały model wyznacza użyteczność wykonania zależną od kontekstu trenera.

Dla dwóch wykonań A i B stosuje się model preferencji typu Bradley–Terry:

```text
P(A lepsze od B | trener, wzorzec)
    = sigmoid(u(A, wzorzec, trener) - u(B, wzorzec, trener))
```

Wersja liniowa umożliwia dokładny rozkład wpływu cech na różnicę użyteczności. Wersja z małym adapterem może być dokładniejsza, ale wymaga osobnego testu wyjaśnień. Należy porównać obie i sprawdzić, czy dodatkowa złożoność rzeczywiście pomaga.

Aktywny moduł wybiera parę o dużym oczekiwanym przyroście informacji o parametrach i rozsądnym koszcie oceny. Nie wybiera jedynie „najbardziej niepewnej” pary, ponieważ niepewność może wynikać z zasłonięcia lub nieporównywalnych fragmentów. Najpierw filtruje się jakość obserwacji i zgodność zadania. Zbyt podobne pary lub powtarzające się zapytania zwiększają obciążenie trenera.

Biomechanika ogranicza pulę wiarygodnych kandydatów i jakość rekonstrukcji, ale preferencja nie może znosić ograniczeń fizycznej obserwowalności. Odpowiedzi trenerów nie są automatyczną etykietą bezpieczeństwa medycznego. Przy dużej niezgodności model zachowuje rozkład priorytetów i ogranicza stanowczość komunikatu.

**Wyjaśnienie:** „w tym zadaniu model przypisuje większą wagę zgodności rytmu niż podobieństwu zakresu; dlatego wskazał ten fragment”. Dowodem są wkłady do konkretnej różnicy wyniku i przykłady odpowiedzi wykorzystane do adaptacji. Interwencja usuwa wskazaną różnicę i sprawdza zmianę rankingu. Wyjaśnienie dotyczy poznanego modelu intencji, nie odczytywania stanu psychicznego trenera.

## 6. Materiał lub obiekt badań

Publiczne zbiory ruchu, takie jak Fit3D i FLAG3D, wspierają encoder [S12](https://fit3d.imar.ro/fit3d), [S14](https://andytang15.github.io/FLAG3D/). Fitness-AQA może dostarczyć dodatkowych etykiet jakości [S16](https://github.com/ParitoshParmar/Fitness-AQA). Nie zapewniają jednak automatycznie powtarzanych, spersonalizowanych preferencji wielu trenerów. Ten element trzeba zebrać samodzielnie.

Plan pilotażu: 6 specjalistów, 8 demonstracji, maksymalnie 20 odpowiedzi adaptacyjnych na demonstrację oraz 15 odrębnych par testowych. To do 1680 odpowiedzi przed uwzględnieniem powtórek i braków. Część pytań powtarza się w losowej kolejności, aby zmierzyć spójność ocen. Faktyczny czas trzeba oszacować na pilotażu 30–50 odpowiedzi, zamiast deklarować z góry „konfigurację w minutę”.

Podział obejmuje nowe ćwiczenia, nowych wykonawców i osobno nowego trenera. Par użytych do adaptacji nie wykorzystuje się do pomiaru końcowej trafności. Modele aktywny i losowy otrzymują taki sam budżet, tę samą pulę kandydatów i jednakowy interfejs. Jeśli nagrania są wielowidokowe, wszystkie widoki jednego zdarzenia pozostają razem.

## 7. Najważniejsze wyniki

**Rzeczywiście zmierzone, lecz wyłącznie syntetyczne:** stałe ziarno 20261018, dane i kod w pakiecie. Jednostki sygnału są umowne, nie są stopniami ani centymetrami. 12 powtórzeń symulacji, po 400 niezależnych par testowych; stały ukryty profil preferencji, ale różne pule i zaszumione odpowiedzi. Poniżej zgodność z ukrytym rankingiem; nawias oznacza odchylenie standardowe między symulacjami, nie przedział ufności dla populacji trenerów.

| Miara | Wynik demonstratora |
|---|---|
| 0 odpowiedzi | 75.5% (±2.5) aktywnie; 75.5% (±2.5) losowo |
| 3 odpowiedzi | 92.7% (±5.4) aktywnie; 82.0% (±9.5) losowo |
| 6 odpowiedzi | 95.7% (±2.9) aktywnie; 86.9% (±9.8) losowo |
| 12 odpowiedzi | 95.7% (±3.0) aktywnie; 93.1% (±5.9) losowo |
| 20 odpowiedzi | 95.6% (±2.8) aktywnie; 93.7% (±6.0) losowo |

Aktywna selekcja szybciej odtwarza profil w tej symulacji. Wynik przy 20 pytaniach nie musi być wyższy niż przy 12 z powodu szumu i skończonej próby. Respondent jest modelem matematycznym, a trzy cechy są gotowymi syntetycznymi streszczeniami różnic. Nie zmierzono czasu ludzi, kosztu anotacji ani skuteczności pełnej porównywarki RGB.

Pełne [metryki JSON](../demo/wyniki/metryki.json), [dane NPZ](../demo/wyniki/dane.npz) i [log uruchomienia](../demo/uruchomienie.txt) umożliwiają sprawdzenie liczb.

**Planowane rezultaty:** model bazowy i adaptacyjny, interfejs porównań, benchmark budżetu pytań oraz raport niezgodności między ekspertami. Kryterium projektowe: osiągnięcie ustalonej zgodności z testowym rankingiem przy co najmniej 25% mniejszym budżecie pytań niż dobór losowy. Docelowy poziom zgodności ustala się po oszacowaniu powtarzalności ocen ludzi; model nie powinien być oceniany względem nierealistycznego pułapu.

Istotny wynik negatywny może pokazać, że aktywne pytania nie pomagają, jeśli największy błąd pochodzi z estymacji pozy albo niejasnego celu ćwiczenia. Należy również zmierzyć, ile adaptacja pogarsza działanie przy innej osobie lub innym widoku.

## 8. Wniosek lub wkład pracy

Potencjalny wkład to generyczna metoda dostrajania znaczenia feedbacku przez przykłady, z kontrolowanym kosztem pracy trenera. Praca wyjaśnia ograniczenie pojedynczego wzorca: podobieństwo nie określa samoistnie ważności różnic. Wartością jest zarówno skuteczny model, jak i ustalenie, kiedy dodatkowa informacja od eksperta jest konieczna.

## 9. Wizja implementowalnego pipeline i architektury

![Architektura z pętlą odpowiedzi trenera.](../wizualizacje/pipeline.svg)

| Moduł | Wejście → wyjście | Zapis do audytu |
|---|---|---|
| Referencja | film + opcjonalny cel → kontekst zadania | identyfikator i wersja instrukcji |
| Porównywarka | wykonania → lokalne cechy różnic | dowody klatkowe i niepewność |
| Model preferencji | cechy + odpowiedzi → posterior priorytetów | wagi, niepewność i historia aktualizacji |
| Aktywny wybór | pula par → następne pytanie | oczekiwana informacja i powód wyboru |
| Odpowiedź trenera | A/B/remis/brak oceny → aktualizacja | czas, treść i opcjonalny komentarz |
| Feedback | priorytety + wykonanie → uporządkowane uwagi | wkłady do wyniku i test interwencji |

Projektowany CLI: `adapt --reference ref.mp4 --budget 6`, następnie `compare --execution user.mp4 --profile task-v2`. API przechowuje `reference_id`, `expert_profile`, `pair_id`, `choice`, `response_time`, `posterior_version` i `evidence_ids`. Odpowiedź „brak oceny” nie może być kodowana jako remis.

Stos: PyTorch dla encodera, prosty model bayesowski lub ensemble dla rankingu, FastAPI i interfejs dwóch zsynchronizowanych klipów. Uczenie modelu preferencji na małej liczbie cech działa na CPU. Historia pozwala wycofać błędnie wprowadzoną ocenę i przeliczyć profil.

**Co można uruchomić już teraz:** [demo.py](../demo/demo.py) oraz [core.py](../demo/core.py) wykonują mechanizm opisany w sekcji wyników. To rzeczywisty kod, a nie pseudokod pełnego systemu. Polecenia `compare`, `edit`, `feedback` i `adapt` opisane wyżej są projektowanym API — nie zostały jeszcze zaimplementowane.

Z katalogu danej koncepcji:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Po instalacji zależności demo działa offline na CPU, bez kont i danych z ograniczonym dostępem. Pakiet przetestowano w Pythonie 3.12.14 z NumPy 2.3.5, SciPy 1.17.0 i Matplotlib 3.10.8. Kod zapisuje dane, metryki oraz wykres SVG i PNG w `demo/wyniki`. Parametr `--out` pozwala zachować osobny katalog nowego uruchomienia.

Pełna implementacja powinna zapisywać wersję danych, podział osób i ćwiczeń, hash wag, konfigurację, jednostki, FPS i czasy etapów. Interfejs musi rozróżniać różnicę obserwowaną, ocenę jej znaczenia i zalecenie. Jedna demonstracja jest wejściem podczas użycia; nie oznacza uczenia całego modelu z jednego filmu.

## 10. Eksperymenty, ryzyka i plan wykonania

Baseline'y: równe wagi, model populacyjny, losowy dobór par, maksymalna niepewność i oczekiwany przyrost informacji. Każdy wynik przedstawia się względem liczby odpowiedzi i czasu trenera. Ablacje usuwają kontekst referencji, jawne pojęcia i model niepewności.

Testy obejmują sprzeczne odpowiedzi, zmianę intencji w czasie, niewidoczną część ciała i ćwiczenie poza repertuarem treningowym. System powinien wykryć brak spójności, a nie po cichu dopasować bardzo pewny profil. Należy sprawdzić, czy aktywna selekcja nie zadaje wyłącznie trudnych, irytujących pytań.

Plan 20 tygodni: 1–4 encoder i baza par; 5–8 ranking i interfejs; 9–11 pilot z trenerami; 12–15 eksperyment główny; 16–18 analiza i XAI; 19–20 opis. Głównym zasobem jest dostęp do ekspertów, nie wielka karta graficzna. Jeśli nie uda się pozyskać ocen ludzi, można ukończyć symulację i analizę algorytmiczną, lecz nie deklarować dostosowania do rzeczywistych intencji trenerów.

## Wizualizacja wykonanego demonstratora

![Wykres danych syntetycznych. Wszystkie najważniejsze liczby i ograniczenia opisano również w sekcji wyników.](../demo/wyniki/eksperyment.svg)

Ilustracja pochodzi z dołączonego kodu i danych; nie przedstawia wyników pełnego systemu RGB.

## 11. Literatura i źródła

Przegląd problemowy, stan na **18.10.2026**. Zakres odczytu i ograniczenia są jawne; brak deklaracji kompletności przeglądu.

- **S09.** Koh i in. (2020). [Concept Bottleneck Models](https://proceedings.mlr.press/v119/koh20a.html). ICML, PMLR 119. Weryfikacja: Strona PMLR i abstrakt.

- **S12.** Zespół AIFit / IMAR (2021). [Fit3D — dokumentacja danych](https://fit3d.imar.ro/fit3d). Oficjalna dokumentacja. Weryfikacja: Pełna strona opisu; osobno strona download.

- **S13.** IMAR (2026). [Fit3D — Terms and Conditions](https://fit3d.imar.ro/legal). Warunki dostępu, odczyt 2026. Weryfikacja: Pełne warunki; download wymaga konta.

- **S14.** Tang i in. (2023). [FLAG3D: A 3D Fitness Activity Dataset with Language Instruction](https://andytang15.github.io/FLAG3D/). CVPR / oficjalny projekt. Weryfikacja: Projekt: abstrakt, modalności i procedura dostępu.

- **S16.** Parmar, Gharat, Rhodin (2022). [Domain Knowledge-Informed Self-supervised Representations for Workout Form Assessment / Fitness-AQA](https://github.com/ParitoshParmar/Fitness-AQA). ECCV / oficjalne repozytorium. Weryfikacja: README: zadanie, trzy ćwiczenia, dostęp i warunki.

- **S17.** Christiano, Leike, Brown, Martic, Legg, Amodei (2017). [Deep Reinforcement Learning from Human Preferences](https://papers.nips.cc/paper/7017-deep-reinforcement-learning). NeurIPS 30. Weryfikacja: Indeksowany abstrakt i metadane oficjalnej publikacji.

## 12. Przykładowe zastosowanie produkcyjne — IntentCoach Workspace

**Aplikacja:** platforma dla trenerów tworzących własne programy ćwiczeń. Specjalista przesyła wzorzec, określa cel i opcjonalnie odpowiada na kilka porównań. Powstaje wersjonowany profil tego zadania, który porządkuje uwagi dla klientów. Dwa programy mogą korzystać z podobnego ruchu, lecz mieć inne priorytety bez pisania nowych reguł w aplikacji.

Pierwsza wersja obejmuje asynchroniczne filmy i pulę pytań zatwierdzaną przez trenera. Oddzielna usługa przechowuje profile i historię odpowiedzi; model ruchu może być wspólny, ale profile różnych klientów nie są automatycznie mieszane. Zmiana celu wymaga nowej wersji, aby wcześniejsze oceny nie zostały błędnie zastosowane do innego zadania.

Wartość produktu mierzą liczba pytań potrzebnych do użytecznej konfiguracji, czas przeglądu serii, zgodność feedbacku z trenerem i łatwość poprawienia błędnego priorytetu. Produkt musi jasno odróżniać „zgodne z tym profilem” od „bezpieczne dla zdrowia”. Komercjalizacja wymaga odpowiednich danych, checkpointów i praw do materiału trenerów; publiczny zbiór badawczy nie usuwa tych wymagań [S13](https://fit3d.imar.ro/legal), [S16](https://github.com/ParitoshParmar/Fitness-AQA).

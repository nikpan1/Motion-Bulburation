# 10. IntentCoach — uczenie tego, co trener uważa za istotne

**Proponowany temat:** „Adaptacja generycznego modelu porównania ćwiczeń do intencji demonstratora przez aktywne uczenie preferencji i wyjaśnialne priorytety korekty”.

**Istota pomysłu:** pojedynczy wzorzec nie mówi, które różnice można tolerować. Trener udostępnia film, a system opcjonalnie prosi go o kilka prostych porównań: „które z tych dwóch wykonań lepiej realizuje cel?”. Z odpowiedzi uczy się priorytetów, zamiast wymagać programowania progów dla danego ćwiczenia.

> Status: koncepcja z działającą symulacją aktywnego uczenia preferencji. Demonstrator korzysta z syntetycznego respondenta, nie z ocen prawdziwych trenerów. Tryb podstawowy nadal wymaga tylko referencji i wykonania; dodatkowe porównania są kosztem adaptacji, który trzeba jawnie zmierzyć.

## 1. Kontekst i problem

Dwa identycznie wyglądające ćwiczenia mogą mieć różne cele. W jednej sesji trener kładzie nacisk na płynność i tempo, w innej na zakres ruchu, a w kolejnej dopuszcza ograniczenie wynikające z indywidualnego planu. Sam film referencyjny jest przykładem realizacji celu, ale nie opisuje całego zbioru akceptowalnych wykonań.

System porównujący wszystkie współrzędne z równymi wagami przypisuje znaczenie przypadkowym szczegółom demonstracji. System oparty wyłącznie na opisie językowym może źle zrozumieć zalecenie. Proponowana praca bada, czy niewielka liczba konkretnych porównań wideo pozwoli wyuczyć **funkcję ważności różnic**, której działanie da się wyjaśnić.

Uczenie z preferencji między trajektoriami ma ugruntowaną podstawę metodologiczną [S17]. Nowością nie byłaby sama regresja preferencji, lecz oszczędna adaptacja oceny par ćwiczeń, transfer do nowego zadania i kontrola wierności wyjaśnienia priorytetów.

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

Encoder porównawczy przetwarza referencję i wykonanie do reprezentacji lokalnych rozbieżności. W interpretowalnym wariancie cechy są pojęciami ruchowymi z regionem i fazą, analogicznie do idei wąskiego gardła pojęciowego [S09]. Następnie mały model wyznacza użyteczność wykonania zależną od kontekstu trenera.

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

Publiczne zbiory ruchu, takie jak Fit3D i FLAG3D, wspierają encoder [S12, S14]. Fitness-AQA może dostarczyć dodatkowych etykiet jakości [S16]. Nie zapewniają jednak automatycznie powtarzanych, spersonalizowanych preferencji wielu trenerów. Ten element trzeba zebrać samodzielnie.

Plan pilotażu: 6 specjalistów, 8 demonstracji, maksymalnie 20 odpowiedzi adaptacyjnych na demonstrację oraz 15 odrębnych par testowych. To do 1680 odpowiedzi przed uwzględnieniem powtórek i braków. Część pytań powtarza się w losowej kolejności, aby zmierzyć spójność ocen. Faktyczny czas trzeba oszacować na pilotażu 30–50 odpowiedzi, zamiast deklarować z góry „konfigurację w minutę”.

Podział obejmuje nowe ćwiczenia, nowych wykonawców i osobno nowego trenera. Par użytych do adaptacji nie wykorzystuje się do pomiaru końcowej trafności. Modele aktywny i losowy otrzymują taki sam budżet, tę samą pulę kandydatów i jednakowy interfejs. Jeśli nagrania są wielowidokowe, wszystkie widoki jednego zdarzenia pozostają razem.

## 7. Najważniejsze wyniki

{{DEMO_RESULTS}}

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

{{RUN_INSTRUCTIONS}}

## 10. Eksperymenty, ryzyka i plan wykonania

Baseline'y: równe wagi, model populacyjny, losowy dobór par, maksymalna niepewność i oczekiwany przyrost informacji. Każdy wynik przedstawia się względem liczby odpowiedzi i czasu trenera. Ablacje usuwają kontekst referencji, jawne pojęcia i model niepewności.

Testy obejmują sprzeczne odpowiedzi, zmianę intencji w czasie, niewidoczną część ciała i ćwiczenie poza repertuarem treningowym. System powinien wykryć brak spójności, a nie po cichu dopasować bardzo pewny profil. Należy sprawdzić, czy aktywna selekcja nie zadaje wyłącznie trudnych, irytujących pytań.

Plan 20 tygodni: 1–4 encoder i baza par; 5–8 ranking i interfejs; 9–11 pilot z trenerami; 12–15 eksperyment główny; 16–18 analiza i XAI; 19–20 opis. Głównym zasobem jest dostęp do ekspertów, nie wielka karta graficzna. Jeśli nie uda się pozyskać ocen ludzi, można ukończyć symulację i analizę algorytmiczną, lecz nie deklarować dostosowania do rzeczywistych intencji trenerów.

{{FIGURE_DEMO}}

{{BIBLIOGRAPHY}}

## 12. Przykładowe zastosowanie produkcyjne — IntentCoach Workspace

**Aplikacja:** platforma dla trenerów tworzących własne programy ćwiczeń. Specjalista przesyła wzorzec, określa cel i opcjonalnie odpowiada na kilka porównań. Powstaje wersjonowany profil tego zadania, który porządkuje uwagi dla klientów. Dwa programy mogą korzystać z podobnego ruchu, lecz mieć inne priorytety bez pisania nowych reguł w aplikacji.

Pierwsza wersja obejmuje asynchroniczne filmy i pulę pytań zatwierdzaną przez trenera. Oddzielna usługa przechowuje profile i historię odpowiedzi; model ruchu może być wspólny, ale profile różnych klientów nie są automatycznie mieszane. Zmiana celu wymaga nowej wersji, aby wcześniejsze oceny nie zostały błędnie zastosowane do innego zadania.

Wartość produktu mierzą liczba pytań potrzebnych do użytecznej konfiguracji, czas przeglądu serii, zgodność feedbacku z trenerem i łatwość poprawienia błędnego priorytetu. Produkt musi jasno odróżniać „zgodne z tym profilem” od „bezpieczne dla zdrowia”. Komercjalizacja wymaga odpowiednich danych, checkpointów i praw do materiału trenerów; publiczny zbiór badawczy nie usuwa tych wymagań [S13, S16].

# 09. FairMotion Compare — błąd wykonania czy inny człowiek i kamera?

**Proponowany temat:** „Wyjaśnialne rozdzielanie istotnych różnic wykonania ćwiczeń od wpływu perspektywy, antropometrii i dopuszczalnego stylu ruchu”.

**Istota pomysłu:** system wyjaśnia nie tylko, dlaczego zgłasza uwagę, lecz także dlaczego jej nie zgłasza. Para nagrań może wyglądać inaczej, mimo zgodnej realizacji zadania. Model ma wskazać, jaka część rozbieżności pochodzi z obserwacji, jaka z osoby, a jaka pozostaje potencjalnym problemem wykonania.

> Status: koncepcja z uruchomionym demonstratorem uczonego podprzestrzennego usuwania zakłóceń. Pokazano również kontrprzykład, w którym taka operacja usuwa rzeczywisty błąd. Demonstrator nie implementuje rzeczywistego modelu kamery ani testu sprawiedliwości na ludziach.

## 1. Kontekst i problem

Użytkownik często nagrywa się z innej wysokości niż trener, ma inne proporcje kończyn i wykonuje ćwiczenie w dopuszczalnie odmienny sposób. Zbyt czuły system zgłosi błędy tam, gdzie widzi różnicę perspektywy. Zbyt niezmienniczy model może uznać za nieistotne właśnie to, co powinno zostać wychwycone, np. zmianę ustawienia kończyny ukrytą przez normalizację.

MV-EQA już uwzględnia różnice widoku i szkieletu [S02](https://doi.org/10.1016/j.engappai.2026.114905). Fitness-AQA bada reprezentacje przydatne do oceny formy [S16](https://github.com/ParitoshParmar/Fitness-AQA). Nowy temat musi więc wykraczać poza „dodanie normalizacji”. Proponowany wkład to **mierzalny bilans usuniętych zakłóceń i zachowanych błędów**, wraz z lokalnym uzasadnieniem decyzji i odmową oceny w sytuacji nieidentyfikowalnej.

## 2. Cel pracy

Wyuczyć porównywarkę, która zachowuje wrażliwość na istotne odstępstwa, a ogranicza wpływ wybranych czynników obserwacyjnych i osobniczych. Model otrzymuje jedną demonstrację podczas użycia; reprezentacji i niezmienniczości uczy się wcześniej na danych wielu osób, ruchów i widoków.

**H1:** kontrolowane uczenie niezmienniczości zmniejszy fałszywe uwagi przy zmianie widoku bez porównywalnego spadku wykrywalności rzeczywistych odstępstw. **H2:** jawna dekompozycja i testy kontrfaktyczne umożliwią rozpoznawanie przypadków, w których „zakłócenie” pokrywa się z sygnałem błędu. **H3:** selektywna ocena poprawi wiarygodność udzielanego feedbacku przy jawnie raportowanym koszcie abstencji.

Główne wyniki to czułość na błędy przy stałej częstości fałszywych uwag oraz krzywa ryzyko–pokrycie. Nie wystarczy sam spadek średniej odległości między szkieletami.

## 3. Motywacja

Ta koncepcja odpowiada na częsty problem wdrożeniowy: rozwiązanie działa przy demonstracji na laboratorium, ale zawodzi w małym mieszkaniu i na innym telefonie. Dla użytkownika istotne jest, aby aplikacja nie nakazywała kopiowania anatomii trenera. Dla specjalisty — aby normalizacja nie ukryła ograniczenia ruchowego, które jest celem obserwacji.

Nazwa „FairMotion” jest nazwą projektową, a nie deklaracją zapewnienia sprawiedliwości. Równość jakości między grupami trzeba sprawdzić na odpowiednich danych. Nie należy wywodzić jej z samego użycia normalizacji długości kości ani z wyniku na syntetycznych postaciach.

## 4. Zakres pracy

MVP obejmuje nieruchomą kamerę i ruchy bez istotnej interakcji z przyrządami. Porównuje fazy wykonania po sprowadzeniu do wspólnej reprezentacji, ale zachowuje oryginalne obserwacje. Rozpatruje trzy czynniki: widok kamery, proporcje szkieletu i dopuszczalną zmienność wykonania. Ostatni czynnik wymaga adnotacji akceptowalności; nie da się go zdefiniować samą geometrią.

Praca nie zakłada pełnego odzyskiwania nieobserwowalnego ruchu 3D z jednego kadru. Gdy dwa różne ruchy dają podobny obraz, poprawnym wynikiem może być brak rozstrzygnięcia. Potrzebny może być krótki drugi widok lub potwierdzenie specjalisty.

Kod nie rozgałęzia się według nazw ćwiczeń. Globalne transformacje i model szkieletu są wspólne, a znaczenie różnic ruchowych uczy się z par ocenionych przez ekspertów. Docelowa metoda musi zachować możliwość oceny nowego ćwiczenia z referencji, nawet jeżeli jej pewność będzie niższa.

## 5. Zastosowana metoda

Encoder pary rozdziela reprezentację zadania, osobniczej struktury i obserwacji. Uczy się na dodatnich parach pokazujących ten sam ruch z różnych kamer oraz na negatywnych parach zawierających różnicę istotną według anotacji. Sama augmentacja perspektywy uczy odporności na kamerę, lecz nie uczy klinicznego znaczenia odstępstwa.

Funkcja straty łączy zgodność par równoważnych, rozdzielenie par o istotnej różnicy i możliwość rekonstrukcji oryginalnej obserwacji. To ostatnie utrudnia ukrywanie wszystkich szczegółów w niewidocznym residualu. Osobne sondy sprawdzają, czy reprezentacja zadania nadal koduje widok lub tożsamość; słaba sonda nie jest jednak ostatecznym dowodem pełnego rozdzielenia czynników.

Biomechanika pomaga przez jawny szkielet, długości segmentów i kontrolę retargetingu. Nie stosuje się dowolnego dopasowania Prokrustesa osobno w każdej klatce: taka operacja mogłaby usunąć prawdziwą zmianę orientacji tułowia. Kalibracja kamery i pozycja odniesienia mają ograniczony zakres, a ich niepewność jest zachowywana.

**Wyjaśnienie** powstaje przez porównanie kontrfaktycznych renderów: ten sam ruch przy innej kamerze, te same rotacje przy innej morfologii oraz rzeczywiście zmieniony ruch przy tej samej kamerze. System pokazuje, które transformacje zmieniają decyzję. Wkłady nie muszą się sumować, bo czynniki oddziałują ze sobą; raportuje się również interakcje.

Jeżeli zbiór wiarygodnych rekonstrukcji prowadzi do różnych uwag, model nie powinien wybierać jednej bez oznaczenia niepewności. Kalibrację bada się na niezależnych osobach i sekwencjach. Metody konforemne mogą pomóc w ustaleniu zbioru decyzji, ale gwarancja nie przenosi się automatycznie na nieznany typ ćwiczenia lub nowy warunek kamery [S21](https://arxiv.org/abs/2107.07511).

## 6. Materiał lub obiekt badań

Fit3D jest użyteczny do analizy wielu widoków i parametrów ciała [S12](https://fit3d.imar.ro/fit3d). Wersję danych trzeba sprawdzić przed eksperymentem: publiczny opis wyraźnie rozróżnia widoki treningowe i ograniczenie widoku w teście. FLAG3D zapewnia dane i rendery dla różnych warunków obserwacji [S14](https://andytang15.github.io/FLAG3D/). Nie należy utożsamiać liczby wyrenderowanych filmów z liczbą niezależnych osób.

Plan własnego pilotażu: 12 osób, 6 ćwiczeń, 3 powtórzenia, równoczesne nagranie dwiema kamerami. Daje to 216 zdarzeń ruchowych i 432 filmy, ale statystycznie nadal tylko 216 zdarzeń. Dwóch ekspertów opisuje akceptowalne różnice i przypadki wymagające oceny. W analizie budowy ciała używa się dobrowolnie dostarczonych lub wyznaczonych proporcji, bez wnioskowania o diagnozie.

Test obejmuje: widok nieobecny w treningu, osobę nieobecną w treningu, nieznane ćwiczenie oraz ich kombinację. Wszystkie widoki jednego zdarzenia są w tej samej części podziału. Dodatkowa seria syntetyczna pozwala niezależnie zmieniać kamerę i ruch, ale wyniki przedstawia się oddzielnie od rzeczywistych nagrań.

## 7. Najważniejsze wyniki

**Rzeczywiście zmierzone, lecz wyłącznie syntetyczne:** stałe ziarno 20261018, dane i kod w pakiecie. Jednostki sygnału są umowne, nie są stopniami ani centymetrami. Na 180 parach wyuczono dwuwymiarową podprzestrzeń zakłóceń; test ma 200 par. Główny generator celowo oddziela błąd od zakłócenia.

| Miara | Wynik demonstratora |
|---|---|
| AUROC: dystans surowy | 0.5511 |
| AUROC: po projekcji | 1.0000 |
| Średni dystans dla samego zakłócenia: przed / po | 2.561 / 0.138 |
| Zachowany sygnał błędu w kontrprzykładzie | 0.00% |

AUROC 1,0 wynika z łatwego, separowalnego generatora i nie jest wynikiem na filmach. W kontrprzykładzie błąd leży w kierunku uznanym za zakłócenie i zostaje praktycznie całkowicie usunięty. To kluczowe ograniczenie, a nie rezultat do ukrycia. Zakłócenia są liniowymi zmianami sygnału, nie fizyczną symulacją kamery.

Pełne [metryki JSON](../demo/wyniki/metryki.json), [dane NPZ](../demo/wyniki/dane.npz) i [log uruchomienia](../demo/uruchomienie.txt) umożliwiają sprawdzenie liczb.

**Planowane rezultaty:** porównywarka z dekompozycją, benchmark odporności i katalog przypadków, w których niezmienniczość szkodzi. Kryterium projektowe: zmniejszenie liczby fałszywych uwag od zmiany widoku o 25% przy utracie czułości na istotne różnice nie większej niż 5 punktów procentowych. Progi są planem, nie wynikiem ani deklaracją klinicznej wystarczalności.

Należy podać rozkład błędów względem widoczności, zakresu widoków i proporcji ciała oraz liczbę przypadków w każdej kategorii. Mały pilotaż może ujawnić nierówności, ale nie wystarczy do dowodu ich nieobecności. Przy abstencji podaje się zarówno jakość odpowiedzi, jak i odsetek użytkowników pozostających bez oceny.

## 8. Wniosek lub wkład pracy

Wkład polega na wyznaczeniu granicy między pożądaną odpornością a utratą ważnej informacji. Dobrze zaprojektowana praca może wykazać, że „bardziej niezmienniczy” nie zawsze znaczy „lepszy do oceny ćwiczenia”. Wyjaśnienie ma pokazywać, dlaczego różnicę zachowano lub pominięto, i kiedy dostępna obserwacja nie pozwala na wiarygodną uwagę.

## 9. Wizja implementowalnego pipeline i architektury

![Architektura porównania z rozdzieleniem czynników.](../wizualizacje/pipeline.svg)

| Moduł | Wejście → wyjście | Kontrola |
|---|---|---|
| Obserwacja | para filmów → poza i hipotezy kamery | maski i niepewność rekonstrukcji |
| Struktura ciała | sekwencja → parametry szkieletu | estymacja z wielu klatek, bez zmiany co klatkę |
| Encoder czynników | poza → zadanie, widok, morfologia | sondy i rekonstrukcja |
| Porównanie | wspólne fazy → różnice istotne i nieustalone | wyuczony evaluator par |
| Kontrfaktyczne widoki | czynniki → testy stabilności | źródło zmiany decyzji |
| Feedback selektywny | rozkład decyzji → uwaga lub prośba o obserwację | jawny powód wstrzymania |

Projektowane wywołanie: `compare --reference ref.mp4 --execution user.mp4 --explain-nuisance`. API zwraca `raw_difference`, `task_difference`, `camera_sensitivity`, `morphology_sensitivity`, `joint_interactions`, `visibility` i `decision_status`. Nie interpretuje tych pól jako procentowych udziałów przyczynowych bez sprawdzenia addytywności.

Stos: gotowy estymator pozy, PyTorch, model kinematyczny, prosty renderer i FastAPI. Wydajność ocenia się osobno dla rekonstrukcji, perturbacji i decyzji; wielokrotne renderowanie może być zbyt kosztowne do działania na telefonie. MVP wykonuje wyjaśnienie po serii, a nie w każdej klatce.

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

Baseline'y: surowa odległość szkieletów, globalna normalizacja, kontrastowy encoder bez dekompozycji i wariant wzorowany na dostępnym MV-EQA. Ablacje sprawdzają wpływ kamery, antropometrii, rekonstrukcji i odmowy oceny. Kluczowy test negatywny wprowadza rzeczywistą różnicę w kierunku, który model nauczył się ignorować.

Ryzyko identyfikowalności jest zasadnicze: nie każdą zmianę da się rozłożyć na niezależne przyczyny z pojedynczego filmu. Dlatego główny eksperyment powinien obejmować dane wielowidokowe lub renderowanie ze znanymi parametrami. Na filmach użytkowników podaje się wyłącznie empiryczną stabilność, nie pełną identyfikację przyczyn.

Plan 20 tygodni: 1–4 dane i baseline; 5–8 uczenie czynników; 9–12 testy kontrfaktyczne; 13–16 eksperymenty i kalibracja; 17–20 demonstrator WWW i opis. Budżet: GPU 16–24 GB, miejsce na cache renderów i czas dwóch ekspertów. Jeśli źródłowe dane nie są dostępne, można przeprowadzić badanie syntetyczne i mały własny pilotaż, ale trzeba odpowiednio ograniczyć deklaracje transferu do realnego świata.

## Wizualizacja wykonanego demonstratora

![Wykres danych syntetycznych. Wszystkie najważniejsze liczby i ograniczenia opisano również w sekcji wyników.](../demo/wyniki/eksperyment.svg)

Ilustracja pochodzi z dołączonego kodu i danych; nie przedstawia wyników pełnego systemu RGB.

## 11. Literatura i źródła

Przegląd problemowy, stan na **18.10.2026**. Zakres odczytu i ograniczenia są jawne; brak deklaracji kompletności przeglądu.

- **S02.** Yongchang Zhang, Boxuan Xu, Zhaowen Lin, Junjie Li, Anlong Ming (2026). [Exercise quality assessment in monocular video streaming](https://doi.org/10.1016/j.engappai.2026.114905). Engineering Applications of Artificial Intelligence 177, 114905. Weryfikacja: Indeksowany tekst wydawcy: abstrakt i fragmenty metody; bez pełnego PDF, bez reprodukcji.

- **S12.** Zespół AIFit / IMAR (2021). [Fit3D — dokumentacja danych](https://fit3d.imar.ro/fit3d). Oficjalna dokumentacja. Weryfikacja: Pełna strona opisu; osobno strona download.

- **S13.** IMAR (2026). [Fit3D — Terms and Conditions](https://fit3d.imar.ro/legal). Warunki dostępu, odczyt 2026. Weryfikacja: Pełne warunki; download wymaga konta.

- **S14.** Tang i in. (2023). [FLAG3D: A 3D Fitness Activity Dataset with Language Instruction](https://andytang15.github.io/FLAG3D/). CVPR / oficjalny projekt. Weryfikacja: Projekt: abstrakt, modalności i procedura dostępu.

- **S16.** Parmar, Gharat, Rhodin (2022). [Domain Knowledge-Informed Self-supervised Representations for Workout Form Assessment / Fitness-AQA](https://github.com/ParitoshParmar/Fitness-AQA). ECCV / oficjalne repozytorium. Weryfikacja: README: zadanie, trzy ćwiczenia, dostęp i warunki.

- **S21.** Angelopoulos, Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511). arXiv:2107.07511, materiał metodologiczny. Weryfikacja: Abstrakt i opis metody zweryfikowane w pierwszej serii.

## 12. Przykładowe zastosowanie produkcyjne — FairMotion Home

**Aplikacja:** domowa porównywarka ćwiczeń działająca z filmami własnego trenera. Przed rozpoczęciem sprawdza widoczność, a po serii wyświetla uwagę tylko wtedy, gdy pozostaje ona stabilna dla wiarygodnych hipotez perspektywy. Przy niejednoznaczności prosi o konkretne dodatkowe ujęcie, np. ponowne nagranie z boku, zamiast podawać pozornie pewny błąd.

Pierwsza wersja może być modułem jakości dla istniejącej aplikacji treningowej: blokuje fałszywe uwagi i wyjaśnia specjaliście przyczynę wstrzymania. Usługa przetwarza parę filmów, przechowuje wersję referencji i zwraca wynik z krótkim podglądem dowodu. Informacje o proporcjach ciała służą analizie ruchu, nie profilowaniu zdrowotnemu.

Wartość mierzą redukcja fałszywych alarmów, skuteczność ponownego nagrania i liczba sesji przerwanych przez wymagania kamery. Konieczne są również wyniki dla różnych warunków użycia, aby poprawa średniej nie ukryła pogorszenia w części grup. Dane badawcze i wagi wymagają audytu przed wdrożeniem komercyjnym [S13](https://fit3d.imar.ro/legal), [S14](https://andytang15.github.io/FLAG3D/). Sama nazwa produktu nie stanowi deklaracji osiągniętej sprawiedliwości.

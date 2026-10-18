# 09. FairMotion Compare — błąd wykonania czy inny człowiek i kamera?

**Proponowany temat:** „Wyjaśnialne rozdzielanie istotnych różnic wykonania ćwiczeń od wpływu perspektywy, antropometrii i dopuszczalnego stylu ruchu”.

**Istota pomysłu:** system wyjaśnia nie tylko, dlaczego zgłasza uwagę, lecz także dlaczego jej nie zgłasza. Para nagrań może wyglądać inaczej, mimo zgodnej realizacji zadania. Model ma wskazać, jaka część rozbieżności pochodzi z obserwacji, jaka z osoby, a jaka pozostaje potencjalnym problemem wykonania.

> Status: koncepcja z uruchomionym demonstratorem uczonego podprzestrzennego usuwania zakłóceń. Pokazano również kontrprzykład, w którym taka operacja usuwa rzeczywisty błąd. Demonstrator nie implementuje rzeczywistego modelu kamery ani testu sprawiedliwości na ludziach.

## 1. Kontekst i problem

Użytkownik często nagrywa się z innej wysokości niż trener, ma inne proporcje kończyn i wykonuje ćwiczenie w dopuszczalnie odmienny sposób. Zbyt czuły system zgłosi błędy tam, gdzie widzi różnicę perspektywy. Zbyt niezmienniczy model może uznać za nieistotne właśnie to, co powinno zostać wychwycone, np. zmianę ustawienia kończyny ukrytą przez normalizację.

MV-EQA już uwzględnia różnice widoku i szkieletu [S02]. Fitness-AQA bada reprezentacje przydatne do oceny formy [S16]. Nowy temat musi więc wykraczać poza „dodanie normalizacji”. Proponowany wkład to **mierzalny bilans usuniętych zakłóceń i zachowanych błędów**, wraz z lokalnym uzasadnieniem decyzji i odmową oceny w sytuacji nieidentyfikowalnej.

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

Jeżeli zbiór wiarygodnych rekonstrukcji prowadzi do różnych uwag, model nie powinien wybierać jednej bez oznaczenia niepewności. Kalibrację bada się na niezależnych osobach i sekwencjach. Metody konforemne mogą pomóc w ustaleniu zbioru decyzji, ale gwarancja nie przenosi się automatycznie na nieznany typ ćwiczenia lub nowy warunek kamery [S21].

## 6. Materiał lub obiekt badań

Fit3D jest użyteczny do analizy wielu widoków i parametrów ciała [S12]. Wersję danych trzeba sprawdzić przed eksperymentem: publiczny opis wyraźnie rozróżnia widoki treningowe i ograniczenie widoku w teście. FLAG3D zapewnia dane i rendery dla różnych warunków obserwacji [S14]. Nie należy utożsamiać liczby wyrenderowanych filmów z liczbą niezależnych osób.

Plan własnego pilotażu: 12 osób, 6 ćwiczeń, 3 powtórzenia, równoczesne nagranie dwiema kamerami. Daje to 216 zdarzeń ruchowych i 432 filmy, ale statystycznie nadal tylko 216 zdarzeń. Dwóch ekspertów opisuje akceptowalne różnice i przypadki wymagające oceny. W analizie budowy ciała używa się dobrowolnie dostarczonych lub wyznaczonych proporcji, bez wnioskowania o diagnozie.

Test obejmuje: widok nieobecny w treningu, osobę nieobecną w treningu, nieznane ćwiczenie oraz ich kombinację. Wszystkie widoki jednego zdarzenia są w tej samej części podziału. Dodatkowa seria syntetyczna pozwala niezależnie zmieniać kamerę i ruch, ale wyniki przedstawia się oddzielnie od rzeczywistych nagrań.

## 7. Najważniejsze wyniki

{{DEMO_RESULTS}}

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

{{RUN_INSTRUCTIONS}}

## 10. Eksperymenty, ryzyka i plan wykonania

Baseline'y: surowa odległość szkieletów, globalna normalizacja, kontrastowy encoder bez dekompozycji i wariant wzorowany na dostępnym MV-EQA. Ablacje sprawdzają wpływ kamery, antropometrii, rekonstrukcji i odmowy oceny. Kluczowy test negatywny wprowadza rzeczywistą różnicę w kierunku, który model nauczył się ignorować.

Ryzyko identyfikowalności jest zasadnicze: nie każdą zmianę da się rozłożyć na niezależne przyczyny z pojedynczego filmu. Dlatego główny eksperyment powinien obejmować dane wielowidokowe lub renderowanie ze znanymi parametrami. Na filmach użytkowników podaje się wyłącznie empiryczną stabilność, nie pełną identyfikację przyczyn.

Plan 20 tygodni: 1–4 dane i baseline; 5–8 uczenie czynników; 9–12 testy kontrfaktyczne; 13–16 eksperymenty i kalibracja; 17–20 demonstrator WWW i opis. Budżet: GPU 16–24 GB, miejsce na cache renderów i czas dwóch ekspertów. Jeśli źródłowe dane nie są dostępne, można przeprowadzić badanie syntetyczne i mały własny pilotaż, ale trzeba odpowiednio ograniczyć deklaracje transferu do realnego świata.

{{FIGURE_DEMO}}

{{BIBLIOGRAPHY}}

## 12. Przykładowe zastosowanie produkcyjne — FairMotion Home

**Aplikacja:** domowa porównywarka ćwiczeń działająca z filmami własnego trenera. Przed rozpoczęciem sprawdza widoczność, a po serii wyświetla uwagę tylko wtedy, gdy pozostaje ona stabilna dla wiarygodnych hipotez perspektywy. Przy niejednoznaczności prosi o konkretne dodatkowe ujęcie, np. ponowne nagranie z boku, zamiast podawać pozornie pewny błąd.

Pierwsza wersja może być modułem jakości dla istniejącej aplikacji treningowej: blokuje fałszywe uwagi i wyjaśnia specjaliście przyczynę wstrzymania. Usługa przetwarza parę filmów, przechowuje wersję referencji i zwraca wynik z krótkim podglądem dowodu. Informacje o proporcjach ciała służą analizie ruchu, nie profilowaniu zdrowotnemu.

Wartość mierzą redukcja fałszywych alarmów, skuteczność ponownego nagrania i liczba sesji przerwanych przez wymagania kamery. Konieczne są również wyniki dla różnych warunków użycia, aby poprawa średniej nie ukryła pogorszenia w części grup. Dane badawcze i wagi wymagają audytu przed wdrożeniem komercyjnym [S13, S14]. Sama nazwa produktu nie stanowi deklaracji osiągniętej sprawiedliwości.

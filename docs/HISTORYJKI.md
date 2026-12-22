# Historyjki do pracy magisterskiej

**Wersja robocza do uzgodnienia** na podstawie [START.md](START.md). Kolejność poniżej to propozycja. Wszystkie historyjki są widoczne od początku. Zanim rozpocznie się programowanie, trzeba zatwierdzić zakres, kryteria i zależności. Żadna z poniższych pozycji nie upoważnia jeszcze do publikacji ani wykonania.

Każdy wiersz odpowiada jednej historyjce. Identyfikator pozostaje stały w specyfikacji, Issue i PR. Kolumna „Po” wskazuje wcześniejsze historyjki. Poszczególne kryteria należy rozbić w tickecie na osobne pola wyboru. Wartości progów pomiarowych i lista ćwiczeń wymagają uzasadnienia na danych.

## A. Ustalenia przed programowaniem

| ID | Po | Jako autor pracy chcę… | Kryteria odbioru i wymagany dowód |
| --- | --- | --- | --- |
| A01 | — | uzgodnić cel i hipotezę z promotorem | Zapisano pytanie, przewidywany efekt oraz wynik, który podważy hipotezę. Autor potwierdził zakres i zarejestrował decyzję promotora. |
| A02 | A01 | ustalić własny wkład na tle literatury | Dla każdej najbliższej pracy podano źródło, oceniane zjawisko i ograniczenia. Tabela wskazuje różnicę względem planowanego badania. |
| A03 | A01 | sprawdzić, czy nagrania nadają się do badania | Udokumentowano dostęp, warunki użycia, widoczność stawów, opis ćwiczeń i dostępne adnotacje na realnej próbce. Lista nie zawiera danych identyfikujących. |
| A04 | A02, A03 | ustalić, kiedy korekta jest zasadna | Dla każdego wybranego ćwiczenia zapisano cel, mierzalne cechy, dopuszczalne różnice i przykłady braku podstaw do decyzji. Źródła i uzasadnienie tolerancji są jawne. |
| A05 | A04 | uzgodnić z oceniającymi procedurę oceny | Istnieją formularz, kryteria trafności i zasady postępowania przy rozbieżności ocen. Potwierdzono możliwość niezależnej oceny albo jawnie zawężono zakres wniosków. |
| A06 | A05 | zatwierdzić protokół i komplet historyjek | Zdefiniowano podział osób, porównanie, miary, odmowy i błędy. Każde wymaganie ma ID oraz przykład odbioru. Autor zatwierdził wersję i wskazał, które zadania może realizować AI. |

## B. Porównanie dwóch nagrań

| ID | Po | Jako osoba ćwicząca chcę… | Kryteria odbioru i wymagany dowód |
| --- | --- | --- | --- |
| B01 | A06 | wskazać wzorzec i własną próbę | Dwie role nagrań pozostają rozróżnialne. Para działa bez opisu. Brak pliku lub uszkodzony film kończy się błędem technicznym. |
| B02 | B01 | otrzymać informację, czego nie da się ocenić | Dla zasłoniętego kolana wynik wskazuje brak danych o jego zgięciu. Nie potwierdza poprawności ani nie sugeruje zmiany. Przypadek kontrolny z widocznym kolanem przechodzi ten warunek. |
| B03 | B01 | porównać odpowiadające sobie momenty | Dla dwóch prób o różnym czasie trwania wskazane fragmenty dotyczą tej samej fazy według niezależnego opisu. Brak pełnego powtórzenia daje informację o ograniczeniu. |
| B04 | B02, B03 | zobaczyć, które cechy ruchu różnią się od pokazu | Na przykładzie z A04 można odtworzyć wartość obu pomiarów, kierunek różnicy oraz fragmenty obu nagrań. Zmiana perspektywy nie uprawnia do porównania nieporównywalnych cech. |
| B05 | B04 | uniknąć zbędnych zaleceń | Wykonanie w przyjętych tolerancjach daje wynik „brak podstaw do korekty”. Testy obejmują wartości po obu stronach granicy oraz przypadek dokładnie na granicy. |

## C. Wskazówka i uzasadnienie

| ID | Po | Jako osoba ćwicząca chcę… | Kryteria odbioru i wymagany dowód |
| --- | --- | --- | --- |
| C01 | B05 | dostać konkretną wskazówkę wynikającą z obserwacji | Dla uzasadnionej różnicy wskazano część ciała, fazę, kierunek i powód. Wariant porównawczy bez jawnego modelu biomechanicznego daje pełne wyjaśnienie. |
| C02 | C01 | poznać przewidywany wpływ zmiany na inne części ciała | Wariant z uwzględnieniem biomechaniki ocenia skutek proponowanej zmiany dla cechy docelowej i cech chronionych. W przypadku testowym zgięcie kolan i pochylenie tułowia są oceniane łącznie. |
| C03 | C02 | zachować elementy ruchu, które już wykonuję dobrze | Zmiana pogarszająca chronioną cechę poza uzgodnioną tolerancję zostaje odrzucona. Przy porównywalnym efekcie preferowana jest mniejsza zmiana zgodnie z A04. |
| C04 | C03 | wiedzieć, dlaczego mimo widocznej różnicy nie ma zalecenia | Jeśli żadna zmiana nie spełnia warunków, wynik wyjaśnia przeszkodę. Test odróżnia ten przypadek od braku danych, braku istotnej różnicy i awarii. |
| C05 | C04 | zrozumieć podstawę każdej sugestii | Oba warianty wskazują moment, obserwację i kryterium użyte przy decyzji. Wielkość zmiany pojawia się tylko przy wystarczającej wiarygodności. Test wykrywa sprzeczność uzasadnienia z pomiarem. |
| C06 | C05 | zobaczyć ruch wykonany i proponowany | Widok rozróżnia obserwację od symulacji oraz zachowuje stronę ciała, kierunek i fazę zgodne z tekstem. Bez uzasadnionej korekty nie pojawia się symulacja zmiany. |

## D. Badanie i tekst pracy

| ID | Po | Jako autor pracy chcę… | Kryteria odbioru i wymagany dowód |
| --- | --- | --- | --- |
| D01 | C06 | odtworzyć porównanie na identycznych próbach | Oba warianty korzystają z tych samych par i kryteriów. Zapisano wersję kodu, anonimowe ID prób, konfigurację i przyczyny odmów. Test wykrywa przeciek uczestników między częściami zbioru. |
| D02 | D01 | zorganizować niezależną ocenę | Wskazówki mają jednolitą formę i ukrytą nazwę metody. Oceniający stosują formularz A05. Brak oceny jest jawny. AI nie zastępuje eksperta. |
| D03 | D02 | porównać trafność przy porównywalnej częstości zaleceń | Raport podaje liczniki, mianowniki, wyniki na osobę, niepewność, zbędne wskazówki i każdy powód braku odpowiedzi. Zestaw kontrolny pozwala ręcznie sprawdzić wyliczenia. |
| D04 | D03 | ocenić osobno wierność i zrozumiałość | Zestawiono treść i obraz z podstawą decyzji, osobno wyniki oceny odbiorców. Brak pomiaru oznaczono jako brak danych. |
| D05 | D04 | przygotować wnioski do pracy i obrony | Każde twierdzenie odsyła do wyniku lub publikacji. Uwzględniono przykłady porażek i ograniczenia. Symulacja nie jest opisana jako poprawa kolejnej próby człowieka. |

## Opcje poza podstawowym zakresem

| ID | Po | Jako użytkownik chcę… | Kryteria odbioru i wymagany dowód |
| --- | --- | --- | --- |
| X01 | B04 | doprecyzować priorytet ćwiczenia opisem | Obsługiwany opis zmienia priorytet według jawnej reguły. Brak opisu nie blokuje porównania. Opis nie zastępuje brakujących obserwacji. |
| X02 | D05 | sprawdzić efekt wskazówki w kolejnym powtórzeniu | Osobny protokół określa porównanie przed i po, sposób oceny i warunki udziału. Wynik opiera się na faktycznie zarejestrowanych próbach. |

Przy zmianie zakresu dopisujemy lub aktualizujemy historyjki przed implementacją i sprawdzamy skutki dla zależności. Pozycje wymagające decyzji autora, promotora lub oceniających nie mogą zostać automatycznie uznane za wykonane.

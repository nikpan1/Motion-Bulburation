# Audyt samodzielności S2 i zasady wykonania

[English](../../en/development/autonomous-execution.md)

## Aktualna zmiana trybu wykonania

Autor zezwolił na samodzielną, kolejną implementację przez subagentów, lokalne testy i osobny commit dla zadania. Uruchomienie wymaganego AI-DLC nie powiodło się, ponieważ zainstalowane narzędzie odrzuca własne sugerowane polecenie wyboru planu. Należy jawnie zachować to ograniczenie podczas dalszej realizacji zlecenia. Obowiązują zasady integralności danych, weryfikacji i rzetelnego statusu.

## Wniosek i zakres

Wszystkie 26 [zadań S2](s2-poc.md) można podjąć bez bieżącego udziału autora. Żadne nie wymaga nagrania przez niego ćwiczenia, ręcznego wyboru przykładów, dostarczenia ocen eksperckich ani zatwierdzania każdego szczegółu implementacji. Ukończenie nadal zależy od dostępnych zasobów, możliwości interpretacji danych, działających integracji i rzeczywistych uprawnień procesu. Przebieg bez nadzoru może zakończyć się użytecznym wynikiem częściowym zamiast ukończeniem wszystkich porównań.

14 listopada 2026 r. autor zlecił audyt samodzielności i wyraził zamiar pracy AI podczas swojej nieobecności. Rutynowe, odwracalne wybory implementacyjne i dotyczące ustawień eksperymentów w S2 traktujemy jako powierzone AI. Ten dokument przygotowuje przyszłe wykonanie; nie uruchamia implementacji ani nie potwierdza skonfigurowania AI-DLC do pracy bez nadzoru. Zachowujemy cel pracy, próbkę dwóch osób i odłożenie [przyszłych rozszerzeń](../future-extensions.md).

## Gotowość zaobserwowana podczas audytu

| Element | Obserwacja | Konsekwencja |
| --- | --- | --- |
| Proces | `aidlc engine status`: brak aktywnego procesu AI-DLC. | Nie można jeszcze potwierdzić skutecznych ustawień samodzielności dla przebiegu. |
| Ustawienia projektu | `aidlc.settings.json` wybiera wyłącznie zestaw modeli balanced. | Nie ustanawia procesu bezobsługowego. |
| Python i narzędzia | Domyślny Python 3.14.8; dostępny uv 0.11.17. | Wybieramy obsługiwany interpreter dla komponentu po sprawdzeniu wymagań pakietów; nie wymuszamy domyślnego Pythona dla wszystkiego. |
| GPU | `nvidia-smi`: RTX 4070 Ti SUPER, 16376 MiB VRAM. | Lokalne eksperymenty GPU są realnym kierunkiem; inferencja bibliotek i zużycie pamięci pozostają niesprawdzone. |
| Dysk | Około 41,4 GiB wolnego miejsca na C:. | Ograniczamy pobieranie i bufory; sprawdzamy miejsce przed dużymi zapisami. |
| Dane | Lokalny manifest próbki istnieje. | S2.3 musi jeszcze sprawdzić pliki, sumy kontrolne i semantykę. |
| Kontrola komputera | Zapytania CIM o pamięć systemową i grafikę były niedostępne w tej sesji. | Korzystamy z pomiarów próbnych uruchomień; nie zakładamy ilości RAM ani nie potwierdzamy pojemności. |

To obserwacje z chwili audytu, a nie wykonane sprawdzenia S2. W audycie nie instalowano modeli, nie wykonywano inferencji ani integracji OpenSim.

## Audyt udziału człowieka dla każdego zadania

„AI” oznacza brak planowanej decyzji człowieka. „Warunkowo” oznacza możliwość braku zewnętrznego dostępu lub dowodów; nie oznacza, że autor musi rozwiązać problem techniczny.

| Zadanie | Udział | Decyzja lub sprawdzenie AI | Gdy nie można kontynuować |
| --- | --- | --- | --- |
| S2.1 | AI | Wybór izolowanych środowisk, struktury CLI/konfiguracji i obsługiwanych interpreterów. | Zachować inne środowiska; zapisać błąd instalacji/uprawnień i kontynuować dokumentację lub niezależne sprawdzenia dopuszczone przez proces. |
| S2.2 | Warunkowo | Pobranie P1, sprawdzenie warunków i pomiar oficjalnej inferencji. | Sprawdzić opisane zgodne środowisko; pozostawić P1 niedostępne i niezależnie zbadać P2. |
| S2.3 | Warunkowo | Audyt metadanych i dokumentacji źródłowej, w tym czwartej wartości 3D. | Wyłączyć nierozstrzygnięte pola/miary; zachować możliwość pracy ze sprawdzonym wideo i adnotacjami. Nie zgadywać jednostek ani indeksowania. |
| S2.4 | AI | Zastosowanie opisanych niżej deterministycznych reguł podziału, wzorca i osoby. | Wykluczyć niejednoznaczne przypadki z uzasadnieniem; zgłosić pusty użyteczny zbiór zamiast wymyślać wzorzec. |
| S2.5 | AI | Dekodowanie klatek i sprawdzenie granic/czasu. | Sprawdzić inny lokalny dekoder w tym samym kontrakcie; oznaczyć uszkodzone wejście jako niedostępne. |
| S2.6 | AI | Definicja schematu i sprawdzenie syntetycznych rekordów niezależnie od interpretacji zbioru. | Odrzucać nieobsługiwane jednostki/układy w rzeczywistym imporcie; rozwój schematu może trwać. |
| S2.7 | Warunkowo | Ustalenie definicji punktów i tożsamości kamery przed importem referencji. | Wyłączyć dotknięte miary referencyjne; nie wprowadzać referencji do inferencji z wideo. |
| S2.8 | AI | Mapowanie P1 i samodzielna kontrola nakładek. | Odrzucić niejednoznaczne śledzenie osoby lub niewystarczające obserwacje; nie prosić nieobecnego autora o oznaczanie przypadków. |
| S2.9 | AI | Implementacja geometrii kąta kolana i opcjonalnego pochylenia tułowia, sprawdzona syntetycznie. | Wstrzymać cechy bez osi odniesienia lub wymaganych punktów. |
| S2.10 | AI | Implementacja dopasowania postępu i mapowania na oryginalny czas. | Raportować błędne lub niepełne powtórzenia. |
| S2.11 | AI | Implementacja ograniczonego DTW i sprawdzenie reguły braków. | Zachować użyteczne A0, gdy A1 nie ma poprawnej ścieżki. |
| S2.12 | Warunkowo | Wczytanie K1, kontrola współrzędnych/ograniczeń i adapter miejsc na modelu. | Zapisać blokadę OpenSim lub zasobu; B0 i niezależna praca nad pozą pozostają możliwe. |
| S2.13 | Warunkowo | Dobór i zapis skalowania wyłącznie z wejścia, obserwowalnych współrzędnych i wag IK. | Raportować brak kalibracji lub nieidentyfikowalność; osobno oznaczać diagnostykę syntetyczną/referencyjną. |
| S2.14 | AI | Zamrożenie głównego dopasowania i ustawień na podstawie danych do opracowania metody. | Zachować A0 jako główny wariant, jeśli nie wykazano korzyści DTW. |
| S2.15 | AI | Zastosowanie jawnie eksperymentalnego progu rozbieżności i określonej najgłębszej fazy. | Zwrócić brak sugestii przy niewystarczających przesłankach; implementacja reguły nie wymaga konsultacji eksperckiej. |
| S2.16 | AI | Przeniesienie zmiany cechy na model, kontrola uzyskanych efektów i ograniczeń. | Odrzucić lub wstrzymać niewykonalną/niejednoznaczną propozycję; nie przycinać jej niejawnie do akceptacji. |
| S2.17 | AI | Dwujęzyczne szablony i kontrola każdego stwierdzenia względem rekordu przesłanek. | Pokazać niedostępność/wstrzymanie zamiast niepopartych uzasadnień. |
| S2.18 | AI | Samodzielna kontrola HTML oraz zgodności obrazów i wykresów. | Zapisać błąd renderowania; zachować wyniki maszynowe. Nie oznaczać kontroli wizualnej jako wykonanej, jeśli jej nie było. |
| S2.19 | AI | Uruchomienie obsługiwanych wariantów, izolacja błędów przypadków i ograniczone próby naprawy. | Jawnie zapisać brakujące warianty; kontynuować inne gotowe przypadki, gdy proces na to pozwala. |
| S2.20 | AI | Raport i rekomendacja oparte na wynikach części do opracowania metody. | Sporządzić raport częściowy nawet przy blokadzie zależności; nie oznacza on ukończenia kroku. |
| S2.21 | Warunkowo | Pobranie i próbne uruchomienie YOLO/MotionBERT niezależnie od pierwszego pipeline'u. | Użyć sprawdzalnego oficjalnego lustra tego samego zasobu; zapisać blokady logowania/licencji/pobierania. |
| S2.22 | AI | Implementacja i sprawdzenie mapowania P2 oraz obsługi czasu. | Zachować wyniki oryginalne; wstrzymać nieobsługiwane 3D zamiast oznaczać 2D jako 3D. |
| S2.23 | Warunkowo | Import K2 przez ten sam adapter i opis różnic modeli. | Pozostawić K2 niedostępne bez blokowania K1; rzeczywiste porównanie wykonać w S2.25. |
| S2.24 | AI | Porównanie sprawdzonych wspólnych obserwacji i raport pokrycia. | Oddzielić brak miary od błędu estymatora; nie twierdzić, że porównanie wykonano bez obu wejść. |
| S2.25 | AI | Porównanie K1/K2 przy stałych obserwacjach i definicjach cech. | Zapisać błędy modeli i niezmierzone efekty; nie zastępować ich własnym modelem. |
| S2.26 | AI | Zamrożenie pełnej konfiguracji, ocena odłożonych przypadków i podsumowanie macierzy. | Raportować niepełne komórki i zachować nieukończony status brakujących wymaganych ścieżek. Napisanie raportu nie wymaga wyboru zwycięskiego modelu przez autora. |

## Domyślne rozstrzygnięcia powierzone AI

To odtwarzalne ustawienia PoC, a nie standardy naukowe lub kliniczne. AI może zmieniać je na podstawie danych do opracowania metody albo danych syntetycznych, zapisując powód i konfigurację przed/po jeszcze przed oceną odłożonych danych.

1. **Środowiska i zasoby.** Używać środowisk lokalnych dla projektu albo osobnych dla komponentów oraz adapterów plikowych. Sprawdzić bieżące oficjalne wymagania przed wyborem wersji; przypiąć działające zestawy. Korzystać z lokalnej inferencji i publicznych zasobów dopuszczających zamierzone badania. S2 nie wymaga płatnych usług ani pobrania pełnego zbioru.
2. **Dobór wejść.** Osoba 4 służy do opracowania metody, osoba 5 do odłożonej oceny. Jako wzorzec zgodnego ćwiczenia/widoku wybrać najwcześniejsze dopuszczalne poprawne powtórzenie osoby 4 według ID nagrania i klatki początkowej. Dopuszczalność wymaga sprawdzonego indeksowania, użytecznej widoczności i braku mającej zastosowanie adnotacji błędu pomiaru ruchu. Wybierać wyłącznie na danych do opracowania metody. Wyłączyć wykonanie wzorcowe i jego drugi widok z ocenianych zapytań tej części; porównanie ze sobą jest tylko próbą uruchomienia. Zapisywać powody pomijania kandydatów.
3. **Wybór osoby.** AI może samodzielnie obejrzeć klatki i ustalić odtwarzalny obszar/tor śledzenia. Niejednoznaczna tożsamość powoduje wykluczenie, a nie prośbę o ręczne etykietowanie przez nieobecnego autora. Cel i przypadki są wspólne dla wariantów pozy; błędy poszczególnych modeli pozostają w statystykach pokrycia.
4. **Jakość obserwacji.** Zaczynać od udokumentowanych domyślnych ustawień inferencji estymatora. Zachować oryginalne znaczenie pewności/widoczności; nie utożsamiać liczbowych wyników między estymatorami. Początkowo wymagać poprawnych obserwacji biodra, kolana i kostki ocenianej strony, co najmniej 80% poprawnych klatek powtórzenia i poprawnych klatek wokół najgłębszej fazy. W początkowym porównaniu nie interpolować przez braki danych. Zapisywać wykluczenia i sprawdzać wrażliwość na części do opracowania metody.
5. **Cechy i faza.** Geometryczne zgięcie kolana definiować jako 180 stopni minus kąt wewnętrzny biodro–kolano–kostka. Najgłębszą fazę wyznaczać przez maksimum średniego poprawnego zgięcia kolan, uśrednianego w wyśrodkowanym oknie pięciu klatek bez przekraczania braków; przy jednej poprawnej stronie stosować zadeklarowany wariant jednostronny. Zapisywać mapowanie na oryginalne klatki. Pochylenie tułowia pozostaje opcjonalne do czasu weryfikacji odpowiedniej osi odniesienia.
6. **Dopasowanie i próg.** Początkowo stosować A0 ze 101 próbkami postępu jako główne dopasowanie. Na tej siatce sprawdzić A1 z promieniami Sakoe–Chiby 5, 10 i 15, zapisując zmiany ścieżek i pokrycie. Nie wybierać DTW tylko dlatego, że zmniejsza ocenianą rozbieżność. Zachować A0, chyba że sprawdzenia syntetyczne i części do opracowania metody uzasadnią opisaną zmianę. Zacząć od progu rozbieżności kolana 10 stopni i analizy wrażliwości 5/10/15 stopni. Wartości opisują eksperymentalne różnice od wzorca, a nie dopuszczalne zakresy ludzkich stawów.
7. **Skalowanie i IK.** Ustalać stałą skalę osoby ze sprawdzonych obserwacji wejściowych, korzystając z pierwszego dopuszczalnego fragmentu kalibracyjnego i odpornych oszacowań segmentów przy opisanym mapowaniu. Nie prosić o nowe nagrania autora ani pomiary antropometryczne do S2. Przy nieustalonej skali metrycznej może działać jawna diagnostyka znormalizowana, lecz nie może deklarować rekonstrukcji metrycznej ani zastępować brakującej kalibracji głównego przebiegu. Korzystać z definicji strukturalnych modelu; nie wymyślać ograniczeń anatomicznych. Zapisywać założenia dla nieobserwowalnych współrzędnych i niezależnie sprawdzać ograniczenia.
8. **Informacja zwrotna.** Opisywać zmierzone różnice i modelowany efekt proponowanej zmiany. Nie twierdzić, że ćwiczenie jest niepoprawne wyłącznie z powodu różnicy od wzorca. Oceny eksperckie i badania z uczestnikami nie są warunkiem ukończenia S2; trafność korekt bez niezależnych dowodów oznaczać jako niezweryfikowaną.
9. **Budżet i naprawa.** Jako domyślne zasady operacyjne dopuszczać najwyżej dwie ponowne próby tej samej nieudanej operacji po konkretnej zmianie diagnostycznej, ograniczyć pojedynczą zewnętrzną instalację/pobieranie do 30 minut i zachować co najmniej 10 GiB wolnego miejsca. Przyjąć miękki limit 15 GiB na dodatkowe środowiska, zasoby i wyniki; gdy przewidywane zużycie go przekroczy, zapisać blokadę zasobów zamiast niejawnie rozszerzać zakres. Limity czasu inferencji wyznaczyć z próbnego uruchomienia i zapisać przed serią. Korzystać ponownie z buforów zadania i nie usuwać danych źródłowych ani niezwiązanych środowisk.
10. **Zakres.** Rutynowe, odwracalne wybory nie wymagają kolejnych pytań. Dostęp do prywatnego zasobu, osobiste dane logowania, płatna usługa, zebranie nowych danych lub zmiana celu badawczego wykraczają poza te założenia. Takie decyzje zapisywać na liście odłożonej, realizując rzeczywiście niezależną pracę. Obecna prośba o przygotowanie planu nie upoważnia do publikacji ani zewnętrznej komunikacji.

## Zależności i użyteczny postęp przy błędach

Numery kroków opisują wyniki, a nie obowiązek wykonania wszystkiego w kolejności liczbowej. Pola zależności określają warunki ukończenia zadania. Audyt usuwa zbędne ograniczenia kolejności i dodaje brakujące zależności od danych:

- S2.6 i S2.9 można rozwijać na rekordach syntetycznych przed uruchomieniem adapterów referencji/wideo.
- S2.12 może sprawdzić OpenSim niezależnie od udanej rekonstrukcji wideo. S2.13 nadal wymaga rzeczywistych obserwacji obrazu i wspólnych cech.
- S2.15, S2.17 i S2.18 mogą utworzyć wskazówki/raport B0 przed istnieniem B2. Integrację B2 trzeba sprawdzić w S2.19.
- S2.21 może sprawdzać drugą ścieżkę pozy po utworzeniu szkieletu projektu. S2.22 nie wymaga działającego adaptera P1.
- S2.23 importuje drugi model niezależnie od ukończenia pierwszego pipeline'u. Rzeczywiste dopasowanie porównawcze należy do S2.25.
- S2.24 jawnie wymaga obu adapterów wizualnych i referencji, zamiast polegać na długim przypadkowym łańcuchu zależności.

Gotowe zadanie wybierać zgodnie z rzeczywistym prowadzeniem procesu. Przy blokadzie zachować błąd i kontynuować wyłącznie pracę dopuszczoną przez proces. Wstrzymana jednostka AI-DLC może zatrzymać całość, nawet jeśli graf zadań ma inną gotową gałąź; nie omijać procesu w celu wykorzystania grafu. Wyniki syntetyczne są danymi testowymi, a nie zamiennikiem sprawdzenia rzeczywistej inferencji. Rozróżniać `Blocked` i `Done`, z odnośnikami do częściowych wyników w polu dowodu wykonania.

## Gotowość AI-DLC i uprawnień

[Skill AI-DLC](../../../.agents/skills/aidlc/SKILL.md) pozostaje punktem wejścia do implementacji. Audyt sprawdził lokalny zakres `poc` i [protokół etapów](../../../.codex/aidlc-common/protocols/stage-protocol.md): zakres włącza potwierdzanie podsumowań, zapisywanie wniosków i pierwszy szkielet rozwiązania, a wyłącza zatwierdzanie planu kodowania. Protokół określa, że samodzielne wykonanie Construction nie znosi włączonych zatwierdzeń podsumowania, planu i szkieletu. Również `guard-policy off` nie usuwa wymagań obecności człowieka. Domyślne ustawienia zakresu nie dowodzą skutecznych ustawień przyszłego przebiegu.

Przed pozostawieniem implementacji bez nadzoru AI musi użyć obsługiwanych mechanizmów procesu, aby ustalić zakres S2 i powierzone decyzje, sprawdzić skuteczne ustawienia oraz wskazać pozostałe obowiązkowe zatwierdzenia człowieka. Wykorzystywać istniejącą instrukcję autora o samodzielności S2 tam, gdzie upoważnia do działania, zamiast prosić o jej powtarzanie. Nie wymyślać odpowiedzi na zatwierdzenie, nie edytować zapisów procesu ani nie twierdzić, że ten Markdown wyłącza punkt kontrolny. Jeśli pozostaje nieusuwalne zatwierdzenie człowieka, przed zadeklarowaniem gotowości wskazać dokładny punkt i wymagane działanie. Zgody narzędzi/środowiska są osobną warstwą i nadal mogą blokować operację.

Próba gotowości powinna również pobrać i wstępnie uruchomić wymagane zasoby, sprawdzić manifest wejść oraz wykonać małą próbę zapisu i wznowienia. S2.2, S2.12 i S2.21 sprawdzić wcześnie, aby ujawnić blokady integracji przed długim przebiegiem. Ten audyt nie zmieniał ustawień procesu ani nie potwierdzał nieprzerwanego wykonania. Po sprawdzeniach raportować gotowość osobno dla bazowego pipeline'u, pełnej macierzy porównań i kontynuacji procesu.

## Przekazanie pracy i dowody ukończenia

Podczas implementacji utrzymywać `data/poc/progress.json` ze statusem kroków, wybraną konfiguracją, ścieżkami wyników, przyczyną błędu i kolejnym działaniem. W tym katalogu procesu utrzymywać krótką, dwujęzyczną notatkę wykonania dla człowieka. Aktualizować ją po każdym ukończonym kroku i przed zatrzymaniem. Decyzje zapisywać jako domyślne wybory AI, a nie osobiste zatwierdzenia autora.

Po powrocie autor powinien otrzymać ukończone kroki, odtwarzalne polecenia, raporty, zablokowane porównania i wyłącznie decyzje pozostające poza powierzonym zakresem. Późniejsza dyskusja naukowa może zmienić progi, interpretację lub kierunek pracy; nie jest warunkiem implementacji i raportowania tego rozpoznawczego PoC.

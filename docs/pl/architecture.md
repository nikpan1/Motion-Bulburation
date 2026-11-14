# Architektura i jej rozwój

[English](../en/architecture.md)

## Zaimplementowana architektura S3

Doprecyzowany przez autora kierunek to **obserwacje pozy → cechy do dopasowania → DTW → interpretacja biomechaniczna → różnice dopasowanych parametrów → wyznaczanie korekt z pomocą modelu → kontrole i wyjaśnienia**. Model biomechaniczny ma pomagać określać zmianę przez interpretowalne parametry stawów i segmentów oraz przewidywane efekty, a nie jedynie sprawdzać propozycję utworzoną osobną regułą kąta.

DTW zapisuje powiązania, a IK zachowuje oryginalny czas każdego nagrania. Parametry bez podstaw do oceny pozostają niedostępne. [Wyniki S3](development/s3-results.md) dokumentują sprawdzoną politykę numeryczną, a [interaktywny podgląd](interactive-viewer.md) pokazuje animację modelu i skutki wybranej korekty.

## Historyczny szkic S1/S2

Dalsza część zachowuje wcześniejszy projekt i ówczesne otwarte wybory. Diagram z rekonstrukcją przed dopasowaniem oraz stwierdzenia o jeszcze niesprawdzonych integracjach dotyczą tamtego etapu, a nie obecnej implementacji ani nowego celu S3.

Ten szkic S1.3 rozwija [problem badawczy](problem.md) w proponowany przebieg analizy od nagrań ćwiczeń do wskazówek. Punktem wyjścia jest wstępna koncepcja autora w `papers/concept/main.tex`. Podział na komponenty i opisane porównanie są roboczymi propozycjami uwzględniającymi [wstępny przegląd literatury](literature-review.md).

## Wejście i wyjście

Analiza otrzymuje nagranie wykonania użytkownika, nagranie wzorcowe tego samego wariantu ćwiczenia oraz opis zamierzonego sposobu wykonania. Opis wskazuje fazy i cechy podlegające ocenie, na przykład głębokość ruchu lub wzajemną orientację segmentów ciała. Kryteria i dopuszczalne odchylenia wymagają udokumentowanego uzasadnienia.

W pierwszym eksperymencie każde nagranie może zawierać jedną wybraną osobę i jedno wskazane powtórzenie. Wzorzec powinien odpowiadać wariantowi ćwiczenia. Proporcje ciała szacujemy osobno dla każdej osoby.

Wynik zawiera niewielką liczbę korekt uporządkowanych według priorytetu, momenty ruchu, których dotyczą, i obserwacje stanowiące ich podstawę. Wskazuje też fragmenty ruchu, których nie można było wiarygodnie ocenić. Wynik może nie zawierać korekt, jeśli oceniane kryteria potwierdzają zgodność wykonania.

## Proponowany przebieg

```mermaid
flowchart TD
    A["Dwa nagrania i kryteria ćwiczenia"] --> B["Sprawdzenie nagrań i wybór powtórzeń"]
    B --> C["Osobne oszacowanie ruchu na każdym nagraniu"]
    C --> D["Przygotowanie porównywalnych cech ruchu"]
    C --> E["Dopasowanie modelu biomechanicznego do każdej osoby"]
    E --> D
    D --> F["Dopasowanie odpowiadających sobie faz ruchu"]
    F --> G["Wykrycie odchyleń i zaproponowanie korekt"]
    G --> H["Sprawdzenie i uporządkowanie korekt"]
    E --> H
    H --> I["Uzasadnienia i wizualna informacja zwrotna"]
    B --> J["Zapis obserwacji, niepewności i decyzji"]
    C --> J
    D --> J
    F --> J
    G --> J
    H --> J
    J --> I
```

Gałąź biomechaniczna jest aktywna w wariantach, które z niej korzystają. Początkowo wszystkie komponenty mogą działać w jednym programie analizującym. Określenie ich wejść i wyjść pozwala sprawdzać poszczególne funkcje.

| Komponent | Wejście | Wynik i odpowiedzialność |
| --- | --- | --- |
| Przygotowanie nagrań | Wideo, znaczniki czasu, opis ćwiczenia | Wybrana osoba i powtórzenie, widoczne części ciała, brakujące klatki i powody odrzucenia fragmentu nienadającego się do analizy. |
| Estymacja ruchu | Przygotowane klatki | Trajektorie punktów ciała ze znacznikami czasu i pewnością obserwacji. Reprezentacja 3D jest rozważana tam, gdzie ćwiczenie wymaga porównania przestrzennego. |
| Rekonstrukcja biomechaniczna | Trajektorie punktów i proporcje danej osoby | Oszacowane konfiguracje stawów, parametry modelu i błędy dopasowania. Jedną z możliwych metod jest kinematyka odwrotna. |
| Przygotowanie cech | Oszacowany ruch lub odtworzone konfiguracje | Cechy z jawnymi definicjami stawów, jednostkami, układami współrzędnych, zasadami skalowania i orientacji oraz niepewnością. |
| Dopasowanie faz | Sekwencje porównywalnych cech | Powiązanie momentów i faz ruchu, jakość dopasowania oraz pierwotne informacje o czasie. |
| Generowanie korekt | Dopasowane cechy i kryteria ćwiczenia | Propozycje zmian powiązane z fazą, częścią ciała, zaobserwowanym odchyleniem i odpowiednim kryterium. |
| Walidacja korekt | Propozycje, sekwencja ruchu i model, jeśli jest używany | Przyjęte lub odrzucone propozycje z uzasadnieniem oraz kolejność prezentacji przyjętych wskazówek. |
| Prezentacja informacji zwrotnej | Wybrane sugestie i zapis ich podstaw | Zwięzłe komunikaty i wyróżnione fragmenty nagrania pokazujące, co zmienić, kiedy i dlaczego. |

## Rola modelu biomechanicznego

S2 zaczyna od gotowych modeli OpenSim: `Rajagopal2016.osim` i `RajagopalLaiUhlrich2023.osim`, z Gait2392 jako późniejszym wariantem porównawczym. OpenSim IK dopasowuje wybrany model do obserwacji. Ten sam model osoby i ograniczenia służą ponownie do walidacji kandydatów korekt. Własny model pozostaje późniejszym eksperymentem uzasadnionym zaobserwowanymi ograniczeniami. Żadnej integracji nie sprawdzono jeszcze lokalnie. [Specyfikacja wariantów technicznych](technical-variants.md) określa pliki modeli, adaptery, ponowne użycie R1 i zasady porównań.

Model ma dwa proponowane zastosowania. Podczas rekonstrukcji opisuje zaobserwowany ruch przez zależności między segmentami i współrzędne stawów. Dla każdego dopasowania należy zachować jego błąd oraz wskazanie fragmentów nagrania, które dostarczyły obserwacji.

Podczas walidacji korekt model sprawdza proponowaną konfigurację lub trajektorię względem zdefiniowanych zakresów ruchu stawów i zależności strukturalnych. Propozycja może zostać zmieniona lub odrzucona, jeśli narusza te ograniczenia. Każda zmiana wymaga ponownego sprawdzenia. Uzyskana ocena dotyczy zgodności z przyjętym modelem. Twierdzenia o obciążeniach lub korzyści klinicznej wymagałyby dodatkowych modeli i dowodów.

Te zastosowania odpowiadają na różne pytania. Rekonstrukcja może zmienić wykrywane odchylenie, a walidacja może zmienić zestaw zaakceptowanych sugestii. Ich wpływ należy oceniać oddzielnie.

Przegląd literatury wskazuje bezpośrednie wyznaczanie kątów stawowych z rotacji modelu ciała jako kolejny wariant przygotowania reprezentacji. OpenCap Monocular i MonoMSK uzasadniają też sprawdzenie wykonalności zintegrowanej rekonstrukcji. Te najnowsze preprinty powinny pomóc w wyborze kandydatów i zaplanowaniu porównania. [Przegląd prac z lat 2025–2026](literature-review.md)

## Porównywalność ruchu i niepewność

Przed dopasowaniem oba nagrania wymagają zgodnych definicji stawów, układów współrzędnych i orientacji. Cechy zależne od proporcji ciała należy normalizować względem oszacowanych wymiarów danej osoby. Trzeba zachować pierwotne oszacowania i opisać przekształcenia, aby można było odnieść korektę do nagrania.

Dopasowanie czasowe powinno łączyć odpowiadające sobie fazy i zachowywać informację o różnicach w ich pierwotnym czasie trwania. Ograniczenia dopasowania powinny zapobiegać dowolnemu łączeniu nieodpowiadających sobie faz. Brakującą fazę należy oznaczyć jako brakującą.

Niepewność powinna towarzyszyć danym przez cały proces. Pewność punktów, błędy rekonstrukcji i jakość dopasowania faz dostarczają różnych informacji o wiarygodności i powinny dać się sprawdzić osobno. Sugestia oparta na zasłoniętym stawie, niestabilnej rekonstrukcji lub niejednoznacznej fazie wymaga jawnej reguły wstrzymania. Wartości progów pozostają do ustalenia. Przy wynikach należy podawać wstrzymane sugestie, przyczyny ich wstrzymania oraz udział nagrań, dla których system zwraca wskazówki.

## Dobór i uzasadnianie korekt

Propozycja powinna łączyć zaobserwowane odchylenie z udokumentowanym kryterium ćwiczenia. Kolejność korekt można ustalać według znaczenia dla kryterium, wiarygodności obserwacji i zgodności z innymi proponowanymi zmianami. Reguła porządkowania i progi wymagają zapisania.

Dla każdej sugestii należy zachować nagranie i klatki źródłowe, wartości cech i wartości wzorcowe, kryterium, proponowany kierunek zmiany, wynik walidacji oraz powód wyboru. Z tego zapisu można generować uzasadnienie. Stały szablon językowy jest możliwym punktem startowym, który ułatwia zachowanie porównywalnej formy komunikatów między wariantami.

Proponowaną korektę można ocenić przez ponowne obliczenie odpowiedniej cechy dla zmodyfikowanego ruchu. Wynik należy przedstawiać jako przewidywany efekt w ramach analizy. Wizualizacje zmienionego ruchu powinny być oznaczone jako wygenerowane propozycje.

## Porównanie odpowiadające na pytanie badawcze

| Wariant | Reprezentacja ruchu | Walidacja propozycji |
| --- | --- | --- |
| B0 | Cechy obliczone geometrycznie z estymacji pozy | Wspólne kryteria ćwiczenia i sprawdzenie wiarygodności obserwacji. |
| B1 | Porównywalne cechy uzyskane przez rekonstrukcję biomechaniczną | Te same wspólne sprawdzenia co w B0. |
| B2 | Ta sama rekonstrukcja co w B1 | Wspólne sprawdzenia oraz ograniczenia modelu biomechanicznego. |

Porównanie B0 z B1 służy ocenie rekonstrukcji, a B1 z B2 ocenie walidacji biomechanicznej. Należy użyć tych samych nagrań, estymatora pozy, zasad wyboru wzorca, kryteriów ćwiczenia, procedury dopasowania i zasad prezentacji. Zmiany dopasowania faz wynikające z rekonstrukcji należy rejestrować. Mogą wymagać dodatkowego porównania ze stałym dopasowaniem.

Ocena obejmie trafność korekt, jasność komunikatów, wierność uzasadnień i udział nagrań, dla których system zwraca wskazówki. Ocena ekspercka zależy od dostępności ekspertów. Zgodność z ograniczeniami modelu można zmierzyć bezpośrednio, a ocena zasadności korekty wymaga niezależnej podstawy. Przy podziale danych na część do opracowania metody i część do oceny nagrania tej samej osoby powinny pozostać razem.

## Decyzje do kolejnej iteracji

### Konkretni kandydaci do S2

[Specyfikacja wariantów technicznych](technical-variants.md) jest źródłem konkretnych wyborów modeli i interfejsów. Wskazuje MediaPipe Full oraz YOLO26s Pose z MotionBERT jako początkowe ścieżki estymacji pozy, gotowe modele OpenSim do rekonstrukcji, dopasowanie liniowe i DTW z ograniczeniami oraz deterministyczne wskazówki z raportami HTML.

Najpierw tworzymy jeden działający pipeline, następnie osobno porównujemy ścieżki pozy i modele ciała, a na końcu wykonujemy połączoną macierz eksperymentów. [Plan S2](development/s2-poc.md) obejmuje pierwszy pipeline oraz stopniowe porównania. Każdą zależność pobieramy i sprawdzamy przed oznaczeniem jako działająca; opisany tutaj model nie jest jeszcze zaimplementowanym komponentem.

### Pozostałe wybory

- Wybrać ćwiczenia, widoki i zasady wyboru wzorca dostępne w materiale badawczym.
- Określić kryteria ćwiczeń i niezależną podstawę oceny korekt.
- Ustalić, które współrzędne stawów da się wiarygodnie odtworzyć z dostępnych widoków.
- Wybrać reprezentację, model, sposób dopasowania i obsługę brakujących obserwacji.
- Określić ograniczenia dopasowania czasowego, progi pewności, generowanie propozycji i ich porządkowanie.
- Wykorzystać przegląd literatury do oceny tych wyborów i aktualizacji szkicu przed implementacją.

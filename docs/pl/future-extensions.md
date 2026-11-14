# Możliwe rozszerzenia poza MVP

[English](../en/future-extensions.md)

Te pomysły zapisujemy do późniejszego rozważenia. Pozostają poza obecnym MVP i [planem S2](development/s2-poc.md), bez zobowiązania do implementacji, harmonogramu ani wybranych modeli. Możemy do nich wrócić po ocenie podstawowego pipeline'u.

## EXT1. Nagranie wzorcowe uzupełnione wskazówkami trenera

Obok nagrania wzorcowego trener mógłby dostarczyć opis zamierzonego wykonania i elementów wymagających szczególnej uwagi, na przykład: „Zwróć szczególną uwagę na ustawienie kolan i tempo schodzenia w dół”. Wejściem mógłby być tekst albo, później, komentarz głosowy zamieniany na tekst.

System interpretowałby te wskazówki jako dodatkowy kontekst do wyboru cech ruchu, oceny odchyleń i ustalania priorytetów informacji zwrotnej. Raport wskazywałby, które sugestie odnoszą się do instrukcji trenera i jakie obserwacje je uzasadniają. Instrukcje niejednoznaczne lub niemożliwe do oceny z nagrania byłyby jawnie oznaczane.

Rozszerzenie wchodziłoby do pipeline'u przy określaniu kryteriów ćwiczenia i wpływało na porównanie oraz wybór wskazówek. Późniejszy eksperyment mógłby porównać te same nagrania z opisem trenera i bez niego, sprawdzając, czy informacja zwrotna lepiej uwzględnia zamierzony akcent bez utraty uzasadnienia opartego na pomiarach.

## EXT2. Generowana animacja korekty w postaci stickmana

Obok sugestii tekstowej system mógłby pokazać krótką animację stickmana porównującą ruch zaobserwowany z proponowanym ruchem po korekcie. Rozwija to opcjonalny pomysł edycji ruchu z pierwotnego konceptu autora.

Jednym z możliwych podejść jest model dyfuzyjny warunkowany odtworzonym ruchem i wybraną korektą. Proponowałby zmodyfikowaną sekwencję ruchu, następnie renderowaną jako stickman. Zamierzona zmiana powinna być widoczna, a niezwiązane z nią części ruchu powinny pozostać możliwie podobne.

Rozszerzenie działałoby po wyborze korekty. Przed prezentacją wygenerowana sekwencja byłaby sprawdzana względem wybranej korekty i tego samego modelu biomechanicznego oraz oznaczana jako wygenerowana propozycja. Samo wygenerowanie ruchu nie potwierdzałoby jego poprawności. Wybór modelu i szczegóły warunkowania pozostają otwarte; istniejący [przegląd literatury](literature-review.md) stanowi punkt wyjścia do późniejszego rozpoznania.

Późniejszy eksperyment mógłby porównać taką prezentację z prostszą wizualizacją tej samej korekty, sprawdzając wierność proponowanej zmianie i to, czy animacja wnosi użyteczną informację. Obecne MVP nie wymaga modelu generatywnego.

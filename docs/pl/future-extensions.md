# Możliwe rozszerzenia poza MVP

[English](../en/future-extensions.md)

Te pomysły rozszerzają [proof of concept z S2](development/s2-poc.md). EXT1 pozostaje pomysłem na później, a EXT2 ma [plan w S5](development/s5-descriptive-feedback-and-diffusion.md).

## EXT1. Nagranie wzorcowe uzupełnione wskazówkami trenera

Obok nagrania wzorcowego trener mógłby dostarczyć opis zamierzonego wykonania i elementów wymagających szczególnej uwagi, na przykład: „Zwróć szczególną uwagę na ustawienie kolan i tempo schodzenia w dół”. Wejściem mógłby być tekst albo, później, komentarz głosowy zamieniany na tekst.

System interpretowałby te wskazówki jako dodatkowy kontekst do wyboru cech ruchu, oceny odchyleń i ustalania priorytetów informacji zwrotnej. Raport wskazywałby, które sugestie odnoszą się do instrukcji trenera i jakie obserwacje je uzasadniają. Instrukcje niejednoznaczne lub niemożliwe do oceny z nagrania byłyby jawnie oznaczane.

Rozszerzenie wchodziłoby do pipeline'u przy określaniu kryteriów ćwiczenia i wpływało na porównanie oraz wybór wskazówek. Późniejszy eksperyment mógłby porównać te same nagrania z opisem trenera i bez niego, sprawdzając, czy informacja zwrotna lepiej uwzględnia zamierzony akcent bez utraty uzasadnienia opartego na pomiarach.

## EXT2. Generowana animacja korekty w postaci stickmana

Obok sugestii tekstowej system mógłby pokazać krótką animację stickmana porównującą ruch zaobserwowany z proponowanym ruchem po korekcie. Rozwija to opcjonalny pomysł edycji ruchu z pierwotnego konceptu autora.

Jednym z możliwych podejść jest model dyfuzyjny warunkowany odtworzonym ruchem i wybraną korektą. Proponowałby zmodyfikowaną sekwencję ruchu, następnie renderowaną jako stickman. Zamierzona zmiana powinna być widoczna, a niezwiązane z nią części ruchu powinny pozostać możliwie podobne.

[Plan S5](development/s5-descriptive-feedback-and-diffusion.md) wskazuje DNO z opublikowanymi wagami MDM. Cele edycji wynikają z wybranej korekty. Wygenerowaną sekwencję plan sprawdza względem tej korekty i tego samego modelu biomechanicznego oraz oznacza jako wygenerowany przykład.

S5 porównuje wygenerowaną animację z dotychczasowym odtwarzaniem korekty wyliczonej przez model, żeby sprawdzić, jak wiernie pokazuje proponowaną zmianę.

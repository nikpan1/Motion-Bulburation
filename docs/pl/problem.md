# Problem badawczy

[English](../en/problem.md)

## Kontekst i cel

W analizie nagrań ruchu człowieka problemem jest rozpoznawanie różnic względem wykonania wzorcowego, które uzasadniają korektę, oraz formułowanie uzasadnień proponowanych zmian. Celem pracy jest ocena wpływu modelu biomechanicznego na trafność i uzasadnienie wskazówek generowanych na podstawie nagrań ruchu człowieka.

Proponowany scenariusz obejmuje osobę ćwiczącą i jej trenera. Trener udostępnia nagranie wzorcowe i przydziela ćwiczenie. Ćwiczący nagrywa własne wykonanie i otrzymuje wskazówki między sesjami. Szerszy scenariusz opisano w [koncepcji funkcjonalnej](concept.md).

## Pytanie badawcze

Jak dodanie modelu biomechanicznego do porównywania nagrań ćwiczeń wpływa na trafność proponowanych korekt, jasność wskazówek i zgodność uzasadnień z podstawą decyzji systemu?

## Proponowane porównanie

Porównamy wskazówki dla tych samych par nagrań z dwóch wariantów. Pierwszy opiera się na estymacji pozy, a drugi dodatkowo wykorzystuje model biomechaniczny. Kinematyka odwrotna jest jednym z możliwych sposobów szacowania ruchu stawów w tym modelu. W obu wariantach użyjemy tych samych nagrań i porównywalnej formy wskazówek, aby można było powiązać różnice z warstwą biomechaniczną.

| Kryterium | Pytanie do oceny | Proponowany sposób sprawdzenia |
| --- | --- | --- |
| Trafność korekty | Czy sugestia dotyczy różnicy w wykonaniu, która uzasadnia korektę? | Porównać sugestie z niezależną oceną eksperta, uwzględniając przypadki dopuszczalnych różnic w wykonaniu. |
| Wierność uzasadnienia | Czy uzasadnienie wskazuje, dlaczego system wybrał tę korektę? | Porównać treść uzasadnienia z zapisem obserwacji i kryteriów faktycznie użytych do wyboru korekty. |
| Jasność wskazówki | Czy wskazówka jasno mówi ćwiczącemu, kiedy i co zmienić? | Poprosić eksperta o ocenę, jak jasno wskazówka określa fazę ruchu, część ciała i zmianę do wykonania. |

Ocena ekspercka jest rozważaną metodą sprawdzenia trafności korekt i jasności wskazówek. Jej zastosowanie zależy od dostępności ekspertów. Związek z wyjaśnialną AI dotyczy podstawy konkretnej decyzji systemu. Przykładowo, jeśli system zasugeruje zmianę głębokości przysiadu, uzasadnienie powinno wskazać obserwację i kryterium, które faktycznie doprowadziły do tej sugestii. Raport NIST jest punktem odniesienia dla tego kryterium wierności. [NISTIR 8312, sekcja 2.3](https://doi.org/10.6028/NIST.IR.8312)

## Otwarte decyzje

Zamierzoną rolę biomechaniki określa teraz [S3](development/s3-model-guided-feedback.md): interpretować ruch przez parametry stawów i segmentów mające podstawy do oceny oraz wykorzystywać te zależności do wyznaczania i wyjaśniania korekt po ustaleniu dopasowania czasowego. Metodę numeryczną sprawdzono na przypadkach rozwojowych. Niezależna ocena wskazówek pozostaje otwarta. [Wyniki S3](development/s3-results.md)

- Wskazać ekspertów i opracować kryteria punktacji trafności korekt oraz jasności wskazówek.
- Wybrać ćwiczenia i nagrania, dla których ekspert może odróżnić różnicę uzasadniającą korektę od dopuszczalnej zmienności wykonania.
- Wybrać parametry biomechaniczne mające podstawy do oceny i kryteria przeszukiwania korekt oraz zamrozić wspólne warunki porównania generatorów.

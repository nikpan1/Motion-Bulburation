# Historia researchu i analizy — Aktywna ergonomia

Data: **18.10.2026**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

Niepewność oceny wskazuje, gdzie naprawdę warto poprawić pomiar. Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

- `human pose estimation counterfactual explanation biomechanics ergonomics RULA 2024 2025`
- `RULA survey method investigation work related upper limb disorders 1993 McAtamney Corlett doi`
- `"Machine Learning and Explainable Artificial Intelligence Using Counterfactual Explanations for Evaluating Posture Parameters" authors`
- `"Ergonomic postural assessment using a new open-source human pose estimation technology" authors`

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

1. **Przejść od oceny do aktywnego pomiaru.** Automatyczna ergonomia i kontrfaktyczne objaśnienia istnieją; wkład ma dotyczyć wartości dodatkowej obserwacji.

2. **Oddzielić reguły od wizji.** RULA wymaga danych kontekstowych i obserwacji nadgarstka; braków nie wolno wypełniać zerem.

3. **Chronić rekonstrukcję przed zmianą celu.** Wynik ergonomiczny nie może wymuszać sztucznie niższego ryzyka przez zmianę estymowanej pozy.

4. **Nazwać demo zgodnie z zakresem.** Użyto skali testowej 0–2, nie tabel RULA. Kod weryfikuje wybór pomiaru, nie pełną ocenę ergonomiczną.

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
| [R06](https://proceedings.mlr.press/v267/zhang25g.html) | Łączy estymację pozy i kształtu z niepewnością i kalibracją konforemną; omawia lukę pokrycia przy niewymienności. | Samo użycie conformal prediction dla pozy człowieka nie jest nową ideą. |
| [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | 90 aktorów, 9 h mocap i 17 h wideo; różne podzbiory mają częściowo pokrywające się modalności. | Nie każda kombinacja klatki, kamery i referencji jest dostępna; nie mylić roku preprintu 2020 z artykułem 2021. |
| [R18](https://arxiv.org/abs/2107.07511) | Kalibracja zbiorów predykcji przez kwantyl wyniku niezgodności. | Wymienność jednostek kalibracji i testu; marginalne pokrycie nie oznacza gwarancji dla każdej podgrupy. |
| [R20](https://pmc.ncbi.nlm.nih.gov/articles/PMC10215866/) | Kontrfaktyczne objaśnienia parametrów postawy są już obecne w literaturze. | Źródło pomocnicze do granicy nowości; brak wniosków o skuteczności planowanego systemu. |
| [R21](https://doi.org/10.1016/0003-6870(93)90080-S) | Metoda przesiewowej oceny ergonomicznej stanowiska i postawy. | Wynik uwzględnia więcej niż same kąty z obrazu; nie jest prawdopodobieństwem urazu. |
| [R22](https://www.sciencedirect.com/science/article/pii/S0169814121000822) | Wizja i ocena ergonomii były wcześniej łączone; znaczenie zasłonięć i kierunku widoku. | Nie proponować automatycznego RULA jako samodzielnej nowości. |
| [R24](https://arxiv.org/abs/2607.08725) | BioModule przewiduje atrybuty biomechaniczne z 17-stawowego szkieletu i bada wpływ modelu upstream. | Odczyt abstraktu nie potwierdza pełnej walidacji fizjologicznej; najnowsza bliska praca. |

## Kryteria włączenia i odrzucenia

Włączano źródła bezpośrednio dotyczące algorytmu, metodologii, danych lub oceny wyjaśnień. Wykluczono marketingowe streszczenia jako dowód jakości naukowej, niesprawdzone rankingi modeli i źródła, których data wykraczałaby poza 18.10.2026. Preprinty oznaczono jako preprinty. Nie twierdzimy, że „brak znalezienia” oznacza „brak publikacji”.

Odrzucono wspólne dla wszystkich kierunków pomysły na wkład ograniczony do połączenia gotowego estymatora, filtra i wykresu. Pozostawiono hipotezę, którą da się obalić, minimalny działający zakres i konkretne ablacje. Nie zadeklarowano treningu dużego modelu ani wdrożenia klinicznego.

## Ograniczenia dostępu i sprawdzenia

Zakres odczytu różni się między pozycjami: część zweryfikowano w tekście metody i wyników, część w oficjalnym abstrakcie lub dokumentacji. Szczegóły podano w `zrodla.json`. Niektóre strony CVF zwracały 403, MDPI 429, a PMC CAPTCHA; korzystano z oficjalnych wersji arXiv lub indeksowanego abstraktu, bez omijania kontroli dostępu. Nie przeprowadzono metaanalizy ani reprodukcji cudzych benchmarków. Artykułów nie skopiowano do pakietu.

Nowość pozostaje hipotezą projektową. Przed rejestracją tematu trzeba uzupełnić cytowania w przód, przeczytać pełne najbliższe prace i zweryfikować bieżące repozytoria oraz licencje checkpointów. Każdy wynik rzeczywisty wymaga pozyskania referencji i audytu mapowania stawów.

## Powiązane artefakty

- [Raport Markdown](../raport/raport.md) i [HTML](../raport/raport.html).
- [Kod demonstratora](../demo/demo.py), [log](../demo/uruchomienie.txt) i [metryki](../demo/wyniki/metryki.json).
- [Rejestr źródeł](zrodla.json), [macierz CSV](macierz_dowodow.csv) i [zapytania](zapytania.json).

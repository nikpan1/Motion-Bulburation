# Historia researchu i analizy — Kontakt z podłożem

Data: **18.10.2026**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

Warunki fizyczne też bywają błędne. Sprawdź ich wpływ na trajektorię. Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

- `WHAM reconstructing world-grounded humans accurate 3D motion CVPR 2024 contact`
- `site:openaccess.thecvf.com PhysPT Physics-aware Pretrained Transformer 2024`
- `AddBiomechanics dataset automated marker based motion capture 2024 2025`
- `site:openaccess.thecvf.com 2025 human pose physics uncertainty contact`

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

1. **Odnieść się do WHAM i PhysPT.** Wykorzystanie kontaktu i fizyki już istnieje. Wkład zawężono do niepewnych założeń i audytu.

2. **Nie mylić mocap z RGB.** AddBiomechanics wspiera testy kinematyka–kontakt, lecz nie przyjęto dostępności filmów do pełnego pipeline.

3. **Zacząć od statycznej kamery.** Jednoczesne rozwiązanie skali, kamery, sił i kontaktu byłoby zbyt szerokie na minimalny zakres.

4. **Nie optymalizować wyłącznie poślizgu.** Demo ujawnia, że twardy kontakt może ograniczyć poślizg kosztem gorszej rekonstrukcji wymachu.

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
| [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | Wariant z co najmniej dwoma smartfonami łączy wizję i modelowanie biomechaniczne. Dane walidacyjne udostępniono przez SimTK. | Wyniki walidacji dotyczą określonej populacji i protokołu, nie dowolnych filmów. |
| [R05](https://arxiv.org/html/2603.24733v1) | WHAM, optymalizacja i model biomechaniczny; raportowany MAE obrotów 4,8° i translacji miednicy 3,4 cm. | To wynik autorów dla ich zadań i protokołu; nie benchmark demonstratorów ani gwarancja kliniczna. |
| [R09](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html) | Rekonstrukcja trajektorii globalnej korzysta z informacji o kontakcie. | Samo ograniczanie poślizgu stóp jest istniejącym rozwiązaniem. |
| [R10](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_PhysPT_Physics-aware_Pretrained_Transformer_for_Estimating_Human_Dynamics_from_Monocular_CVPR_2024_paper.html) | Model uwzględniający fizykę rozwija rekonstrukcję ruchu o dynamikę. | Nie przyjęto szczegółowych wartości liczbowych bez odtworzenia protokołu. |
| [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | 90 aktorów, 9 h mocap i 17 h wideo; różne podzbiory mają częściowo pokrywające się modalności. | Nie każda kombinacja klatki, kamery i referencji jest dostępna; nie mylić roku preprintu 2020 z artykułem 2021. |
| [R15](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html) | Ewaluacja w warunkach naturalnych; protokół rozróżnia dopasowanie Prokrustesa i ocenę bez niego. | Nie używać PA-MPJPE jako jedynej miary globalnej trajektorii. |
| [R16](https://arxiv.org/abs/2406.18537) | Wersja 1.0: 273 uczestników, ponad 70 h, ponad 24 mln klatek; mocap i siły. | Nie zakładać dostępności sparowanych filmów; dataset nie zastępuje źródła RGB. |
| [R17](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0295152) | Automatyzuje skalowanie modelu i rozwiązanie IK/ID z danych ruchu. | Usługa hostowana udostępnia uploady; dane ograniczone licencją należy przetwarzać lokalnie. |
| [R28](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006223) | Środowisko modelowania układu mięśniowo-szkieletowego. | Wynik modelu zależy od parametrów, warunków brzegowych i założeń; nie jest bezpośrednim pomiarem sił. |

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

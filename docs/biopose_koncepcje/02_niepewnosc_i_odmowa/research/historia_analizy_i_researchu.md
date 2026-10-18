# Historia researchu i analizy — Niepewność i odmowa

Data: **18.10.2026**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

Kalibracja po korekcie i jasna odpowiedź, kiedy obserwacja nie wystarcza. Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

- `conformal prediction 3D human pose estimation uncertainty DiffPose D3DP 2023`
- `conformal prediction human pose estimation 3D pose uncertainty calibration`
- `site:github.com CUPS Harry Zhang Carlone`

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

1. **Uwzględnić CUPS jako bliską pracę.** Po znalezieniu ICML 2025 odrzucono twierdzenie o nowości samej kalibracji konforemnej dla pozy.

2. **Kalibrować cały pipeline po korekcie.** Operacje po kalibracji mogą zmieniać pokrycie; zamrożony solver jest częścią modelu.

3. **Grupować po osobie lub sekwencji.** Losowy podział zależnych klatek nie uzasadnia gwarancji pokrycia dla nowych osób.

4. **Pokazać zmianę domeny.** Demo celowo zwiększa błąd wejściowy; utrata pokrycia jest wynikiem, nie usterką ukrytą w raporcie.

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
| [R01](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) | Model reprezentacji ruchu i praktyczny baseline liftingu 2D→3D. | Nie stanowi sam w sobie walidacji anatomii ani wyjaśnień korekty. |
| [R06](https://proceedings.mlr.press/v267/zhang25g.html) | Łączy estymację pozy i kształtu z niepewnością i kalibracją konforemną; omawia lukę pokrycia przy niewymienności. | Samo użycie conformal prediction dla pozy człowieka nie jest nową ideą. |
| [R07](https://arxiv.org/abs/2303.11579) | D3DP generuje wiele hipotez; JPMA agreguje stawy według reprojekcji. | Rozrzut hipotez nie jest automatycznie skalibrowanym prawdopodobieństwem błędu. |
| [R08](https://openaccess.thecvf.com/content/ICCV2023/html/Holmquist_DiffPose_Multi-hypothesis_Human_Pose_Estimation_using_Diffusion_Models_ICCV_2023_paper.html) | Alternatywna estymacja wielohipotezowa z uwzględnieniem niejednoznaczności obserwacji 2D. | W 2023 r. ukazało się kilka różnych prac o nazwie DiffPose; autorzy są konieczni w cytowaniu. |
| [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | 90 aktorów, 9 h mocap i 17 h wideo; różne podzbiory mają częściowo pokrywające się modalności. | Nie każda kombinacja klatki, kamery i referencji jest dostępna; nie mylić roku preprintu 2020 z artykułem 2021. |
| [R14](https://vision.imar.ro/human3.6m/description.php) | Standardowy zbiór pozy 3D i obrazów do kontrolowanej ewaluacji. | Dostęp akademicki; mała liczba osób testowych ogranicza wnioskowanie populacyjne. |
| [R15](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html) | Ewaluacja w warunkach naturalnych; protokół rozróżnia dopasowanie Prokrustesa i ocenę bez niego. | Nie używać PA-MPJPE jako jedynej miary globalnej trajektorii. |
| [R18](https://arxiv.org/abs/2107.07511) | Kalibracja zbiorów predykcji przez kwantyl wyniku niezgodności. | Wymienność jednostek kalibracji i testu; marginalne pokrycie nie oznacza gwarancji dla każdej podgrupy. |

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

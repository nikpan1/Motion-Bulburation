# Historia researchu i analizy — Audyt korekty

Data: **18.10.2026**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

Korekta pozy, której wpływ można sprawdzić przez interwencję w model. Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

- `biomechanical constraints explainable 3D human pose estimation KinePose physics 2025 2026`
- `MotionBERT unified perspective learning human motion representations ICCV 2023 MixSTE 2022`
- `explainable human pose estimation biomechanical constraints counterfactual explanation`
- `site:arxiv.org 2025 2026 biomechanical human pose estimation BioPose`

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

1. **Ograniczyć tezę nowości.** BioPose, KinePose i OpenCap Monocular już łączą wizję z ograniczeniami. Wkład przeniesiono na audyt wpływu korekt.

2. **Zrezygnować z samej mapy uwagi.** Wybrano wykonywalne interwencje w solver i mierzalną zmianę pozy; mapa uwagi nie wystarcza jako wyjaśnienie.

3. **Oddzielić kąty geometryczne od anatomii.** Pełne rotacje nie są identyfikowalne z dowolnego szkieletu punktowego.

4. **Uruchomić mniejszy mechanizm.** Demo sprawdza korektę dwusegmentowej nogi i trzy ablacje; pełne RGB/3D pozostaje zadaniem pracy.

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
| [R01](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) | Model reprezentacji ruchu i praktyczny baseline liftingu 2D→3D. | Nie stanowi sam w sobie walidacji anatomii ani wyjaśnień korekty. |
| [R02](https://arxiv.org/html/2501.07800v1) | Łączy rekonstrukcję siatki, NeurIK i dopasowanie do 2D; bezpośrednia praca pokrewna. | Nie traktować samego dołączenia IK jako nowości; różne definicje błędów kątowych. |
| [R03](https://arxiv.org/abs/2207.12841) | Pozycje punktów nie wyznaczają jednoznacznie pełnych obrotów segmentów; IK z ograniczeniami czasowymi. | Nie wyciągać pełnej orientacji stawu z trzech punktów bez dodatkowych założeń. |
| [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | Wariant z co najmniej dwoma smartfonami łączy wizję i modelowanie biomechaniczne. Dane walidacyjne udostępniono przez SimTK. | Wyniki walidacji dotyczą określonej populacji i protokołu, nie dowolnych filmów. |
| [R05](https://arxiv.org/html/2603.24733v1) | WHAM, optymalizacja i model biomechaniczny; raportowany MAE obrotów 4,8° i translacji miednicy 3,4 cm. | To wynik autorów dla ich zadań i protokołu; nie benchmark demonstratorów ani gwarancja kliniczna. |
| [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | 90 aktorów, 9 h mocap i 17 h wideo; różne podzbiory mają częściowo pokrywające się modalności. | Nie każda kombinacja klatki, kamery i referencji jest dostępna; nie mylić roku preprintu 2020 z artykułem 2021. |
| [R14](https://vision.imar.ro/human3.6m/description.php) | Standardowy zbiór pozy 3D i obrazów do kontrolowanej ewaluacji. | Dostęp akademicki; mała liczba osób testowych ogranicza wnioskowanie populacyjne. |
| [R19](https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html) | Wygląd mapy saliency nie wystarcza do oceny jej zależności od modelu i danych. | Badano konkretne metody saliency; nie jest to dowód niewiarygodności wszystkich wyjaśnień. |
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

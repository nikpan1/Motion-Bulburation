# Historia researchu i analizy — Personalizacja ruchu

Data: **18.10.2026**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

Osobniczy model, który nie usuwa asymetrii pod pozorem poprawy pomiaru. Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

- `adaptive biomechanical constraints pathological gait markerless pose estimation personalization`
- `personalized biomechanical pose estimation pathological motion preserving abnormal gait`
- `3D pose estimation pathological gait dataset spinal cord injury public dataset 2026`
- `MoVi large multi purpose human motion video dataset 2020 Scientific Data 90`

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

1. **Rozdzielić rekonstrukcję i diagnozę.** DPPD bada personalizowaną analizę patologii; tutaj celem jest zachowanie rzeczywistej kinematyki.

2. **Uwarunkować zakres kliniczny.** Dokumentacja SCAI-SCI nie daje surowego RGB i wymaga credentialed access; dostęp do plików nie został potwierdzony.

3. **Zabezpieczyć wariant minimalny.** MoVi i kontrolowane zmiany ruchu umożliwiają pracę bez rekrutacji pacjentów; nie zastępują walidacji klinicznej.

4. **Oddzielić kalibrację od testu.** Demonstrator dopasowuje model na odrębnych próbkach i jawnie zakłada znaną fazę.

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
| [R01](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) | Model reprezentacji ruchu i praktyczny baseline liftingu 2D→3D. | Nie stanowi sam w sobie walidacji anatomii ani wyjaśnień korekty. |
| [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | Wariant z co najmniej dwoma smartfonami łączy wizję i modelowanie biomechaniczne. Dane walidacyjne udostępniono przez SimTK. | Wyniki walidacji dotyczą określonej populacji i protokołu, nie dowolnych filmów. |
| [R11](https://openaccess.thecvf.com/content/ICCV2021/html/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.html) | Wyuczony prior ruchu może wspierać optymalizację niejednoznacznych obserwacji. | Prawdopodobny ruch w rozkładzie treningowym nie musi odpowiadać ruchowi konkretnej osoby. |
| [R12](https://amass.is.tue.mpg.de/) | Ujednolicone sekwencje mocap i modele ciała przydatne do priorów oraz kontrolowanych projekcji. | AMASS sam nie jest ogólnym zbiorem zsynchronizowanych filmów RGB; sprawdzić pokrycie zbiorów źródłowych. |
| [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | 90 aktorów, 9 h mocap i 17 h wideo; różne podzbiory mają częściowo pokrywające się modalności. | Nie każda kombinacja klatki, kamery i referencji jest dostępna; nie mylić roku preprintu 2020 z artykułem 2021. |
| [R25](https://pubmed.ncbi.nlm.nih.gov/41398059/) | Ocena modeli na chodzie osób z SCI; wybór baseline’u zależy od populacji. | Nie przenosić rankingu modeli na inne zadania; dostęp do danych wymaga osobnego potwierdzenia. |
| [R26](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset) | Opisuje mocap i modele SMPL z wideo; brak surowych nagrań. Wskazuje dostęp credentialed przez PhysioNet. | W cytowaniu repozytorium jest DOI TODO. Nie uznano za gotowy, pozyskany zbiór; potrzebny gate dostępu. |
| [R27](https://ojs.aaai.org/index.php/AAAI/article/view/37927) | Personalizacja i wyróżnianie anomalii chodu są badane, m.in. w DPPD. | Przewidywanie cech patologii to inny cel niż zachowanie referencyjnej kinematyki przez moduł korekty. |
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

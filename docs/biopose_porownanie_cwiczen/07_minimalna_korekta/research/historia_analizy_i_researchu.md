# Historia researchu — MotionPatch

Data: **18.10.2026**. Audytowalny zapis źródeł, wykonanych działań i decyzji projektowych. Nie jest transkryptem prywatnego rozumowania ani pełnym przeglądem systematycznym.

## Pytanie badawcze

Wyjaśnienie jako oszczędna edycja ruchu użytkownika, kontrolowana niezależną oceną.

## Wykonane działania

1. Przeszukano literaturę o porównywaniu demonstracji, temporal alignment, feedbacku i uczeniu reprezentacji. Zapytania poniżej wykonano w ramach wspólnego przeglądu; dalsze otwarcia objęły wydawców i oficjalne projekty.
2. Zweryfikowano bliskie systemy, zamiast przyjmować, że samo zestawienie filmu trenera z użytkownikiem jest nowe.
3. Sprawdzono modalności, etykiety i dostęp do danych. Oddzielono instrukcję ćwiczenia, ocenę globalną, lokalną adnotację błędu i preferencję eksperta.
4. Opracowano hipotezę, baseline'y, ablacje, granice generyczności i wymagane podziały eksperymentalne.
5. Zaimplementowano i uruchomiono demonstrator: PCA wyuczone na akceptowanych wariantach i rzadka edycja kanału; bez biomechaniki 3D. Wyniki finalnego raportu pochodzą z pliku JSON, a nie z ręcznie dobranych liczb.
6. Z jednego źródła tekstowego wygenerowano pełne warianty Markdown i HTML oraz ilustracje. Dodano przykład aplikacji na końcu raportu. Nie przeprowadzono badania rynku ani wdrożenia produktu.

## Główna decyzja projektowa

Zawężono wkład do minimalności i wierności edycji; sama generacja korekty występuje już w literaturze.

Wspólne ograniczenie: odchylenie od jednego wzorca nie oznacza samo w sobie niebezpiecznego błędu. Proponowany system uczy reprezentację na innych danych, a nowy film służy jako referencja podczas użycia. Nie wprowadzono tabel progów dla nazwanych ćwiczeń.

## Zapytania użyte w tym kierunku

- `ExpertAF expert action feedback exercise reference motion 2024 2025`
- `PoseFix correcting 3D human poses natural language MotionFix text motion editing`
- `personalized exercise coaching reference demonstration explainable feedback unseen exercises 2026`

## Macierz dowodów i granic interpretacji

| Źródło | Ustalenie | Ograniczenie |
|---|---|---|
| [S06](https://vision.cs.utexas.edu/projects/ExpertAF/) | Generuje komentarz oraz demonstrację korekty na podstawie wideo i pozy. | To bezpośrednie pokrewieństwo; płynny komentarz nie dowodzi wierności przyczynowej. |
| [S07](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html) | Łączy różnice między pozami z opisami korekt. | Pojedyncze pozy nie rozwiązują dopasowania całego ćwiczenia. |
| [S08](https://motionfix.is.tue.mpg.de/) | Edycja sekwencji ruchu warunkowana tekstem. | Edytowany ruch nie jest automatycznie poprawny biomechanicznie ani rehabilitacyjnie. |
| [S12](https://fit3d.imar.ro/fit3d) | Wiele ćwiczeń, 3D i segmentacja powtórzeń wspierają badanie transferu. | Opis wskazuje 47 ćwiczeń; abstrakt mówi ponad 37. Wersję i faktyczną zawartość trzeba zamrozić przed podziałem. |
| [S13](https://fit3d.imar.ro/legal) | Licencja dotyczy niekomercyjnych badań; ogranicza również trening do zastosowań komercyjnych. | Prototyp badawczy nie daje automatycznie prawa do komercjalizacji wytrenowanych wag. |
| [S19](https://motionfix.is.tue.mpg.de/license.html) | Opisy i metadane MotionFix udostępniono na CC BY 4.0. | Licencja opisów nie zastępuje licencji źródłowych ruchów AMASS ani modeli ciała. |

## Korekty bibliograficzne i selekcja

TechCoach ma wcześniejszy preprint z innym tytułem i metadanymi; w raporcie cytowana jest publikacja AAAI 2026 ze strony wydawcy. MotionFix to SIGGRAPH Asia 2024. EFA cytowano w jednoznacznie zweryfikowanej wersji arXiv, bez przypisywania niesprawdzonego statusu czasopisma. W dokumentacji Fit3D występuje 47 ćwiczeń, podczas gdy abstrakt używa sformułowania „ponad 37”; nie ujednolicono tych liczb pozorną precyzją.

Wykluczono komercyjną stronę skanera Fit3D jako źródło warunków zbioru IMAR, niespokrewniony projekt FiT3D o reprezentacji obrazów i prace o odtwarzaniu obrazu, które wyszukiwarka dopasowała do słowa alignment. Nie użyto marketingowych porównań ani wtórnych rankingów jako dowodu przewagi. Materiał z datą wydania po dacie przeglądu nie stanowi podstawy wniosków.

## Zakres weryfikacji i ograniczenia

Część źródeł sprawdzono na oficjalnych stronach projektów, część przez abstrakty i indeksowane fragmenty wydawców. Status każdej pozycji znajduje się w zrodla.json. Niektóre otwarcia CVF i ScienceDirect zwróciły 403; nie obchodzono ograniczeń. W szczególności MV-EQA wymaga jeszcze lektury pełnego tekstu przed ostateczną deklaracją nowości i wyborem benchmarku.

Nie pobierano chronionych danych, nie zakładano kont, nie przyjęto umów i nie kontaktowano się z autorami. Proponowane liczebności badań są planem. Dema są syntetyczne; nie dowodzą transferu na nowe rzeczywiste ćwiczenia. Nowość jest kandydaturą do sprawdzenia przez promotora i rozszerzony przegląd cytowań.

## Artefakty

- [Raport Markdown](../raport/raport.md) oraz [HTML](../raport/raport.html).
- [Kod](../demo/demo.py), [rdzeń](../demo/core.py), [log](../demo/uruchomienie.txt) i [metryki](../demo/wyniki/metryki.json).
- [Źródła](zrodla.json), [macierz CSV](macierz_dowodow.csv), [zapytania](zapytania.json).

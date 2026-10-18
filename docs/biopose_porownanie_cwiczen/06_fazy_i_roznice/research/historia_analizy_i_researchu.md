# Historia researchu — PhaseLens

Data: **18.10.2026**. Audytowalny zapis źródeł, wykonanych działań i decyzji projektowych. Nie jest transkryptem prywatnego rozumowania ani pełnym przeglądem systematycznym.

## Pytanie badawcze

Wyjaśnienie różnicy po rozdzieleniu przebiegu ruchu i tempa.

## Wykonane działania

1. Przeszukano literaturę o porównywaniu demonstracji, temporal alignment, feedbacku i uczeniu reprezentacji. Zapytania poniżej wykonano w ramach wspólnego przeglądu; dalsze otwarcia objęły wydawców i oficjalne projekty.
2. Zweryfikowano bliskie systemy, zamiast przyjmować, że samo zestawienie filmu trenera z użytkownikiem jest nowe.
3. Sprawdzono modalności, etykiety i dostęp do danych. Oddzielono instrukcję ćwiczenia, ocenę globalną, lokalną adnotację błędu i preferencję eksperta.
4. Opracowano hipotezę, baseline'y, ablacje, granice generyczności i wymagane podziały eksperymentalne.
5. Zaimplementowano i uruchomiono demonstrator: Klasyczne DTW, lokalizacja pozostałej różnicy; bez treningu encodera. Wyniki finalnego raportu pochodzą z pliku JSON, a nie z ręcznie dobranych liczb.
6. Z jednego źródła tekstowego wygenerowano pełne warianty Markdown i HTML oraz ilustracje. Dodano przykład aplikacji na końcu raportu. Nie przeprowadzono badania rynku ani wdrożenia produktu.

## Główna decyzja projektowa

Wydzielono ocenę przebiegu czasu, aby elastyczne dopasowanie nie usuwało błędów czasowych.

Wspólne ograniczenie: odchylenie od jednego wzorca nie oznacza samo w sobie niebezpiecznego błędu. Proponowany system uczy reprezentację na innych danych, a nowy film służy jako referencja podczas użycia. Nie wprowadzono tabel progów dla nazwanych ćwiczeń.

## Zapytania użyte w tym kierunku

- `exercise reference video comparison explainable feedback one shot motion assessment temporal alignment 2025 2026`
- `Temporal Cycle Consistency Learning video alignment CVPR 2019 CARL 2022`
- `CARL contrastive action representation learning temporal alignment CVPR 2022`
- `"Exercise quality assessment in monocular video streaming" authors`

## Macierz dowodów i granic interpretacji

| Źródło | Ustalenie | Ograniczenie |
|---|---|---|
| [S01](https://fit3d.imar.ro/) | Porównanie ruchu z demonstracjami i lokalizowany feedback już istnieją. | Samo połączenie estymatora pozy i porównania nie stanowi nowego wkładu. |
| [S02](https://doi.org/10.1016/j.engappai.2026.114905) | MV-EQA łączy dopasowanie widoku i szkieletu, MF-DTW oraz feedback. | Najbliższy konkurent; nie zweryfikowano pełnego kodu ani przewagi ilościowej proponowanych metod. |
| [S03](https://openaccess.thecvf.com/content_CVPR_2019/html/Dwibedi_Temporal_Cycle-Consistency_Learning_CVPR_2019_paper.html) | Samonadzorowane uczenie reprezentacji do dopasowania faz filmów. | Zgodność faz nie oznacza poprawności ćwiczenia. |
| [S04](https://openaccess.thecvf.com/content/CVPR2022/html/Chen_Frame-Wise_Action_Representations_for_Long_Videos_via_Sequence_Contrastive_Learning_CVPR_2022_paper.html) | CARL uczy reprezentacje klatek przez kontrastowanie sekwencji. | Nie jest gotowym klinicznym systemem oceny ruchu. |
| [S05](https://proceedings.mlr.press/v70/cuturi17a.html) | Różniczkowalne dopasowanie sekwencji umożliwia uczenie metryki. | Elastyczne dopasowanie może usunąć istotną różnicę czasową. |
| [S12](https://fit3d.imar.ro/fit3d) | Wiele ćwiczeń, 3D i segmentacja powtórzeń wspierają badanie transferu. | Opis wskazuje 47 ćwiczeń; abstrakt mówi ponad 37. Wersję i faktyczną zawartość trzeba zamrozić przed podziałem. |
| [S13](https://fit3d.imar.ro/legal) | Licencja dotyczy niekomercyjnych badań; ogranicza również trening do zastosowań komercyjnych. | Prototyp badawczy nie daje automatycznie prawa do komercjalizacji wytrenowanych wag. |
| [S14](https://andytang15.github.io/FLAG3D/) | Bogactwo klas i instrukcji wspiera pretraining i transfer. | Instrukcja działania nie jest etykietą błędu; dostęp wymaga podpisania umowy i kontaktu z autorami. |
| [S15](https://pubmed.ncbi.nlm.nih.gov/31217121/) | 78 osób, pięć ćwiczeń, RGB-D, szkielet i oceny kliniczne. | Globalne oceny i cechy specyficzne dla ćwiczeń nie zastąpią lokalnych etykiet wyjaśnień. |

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

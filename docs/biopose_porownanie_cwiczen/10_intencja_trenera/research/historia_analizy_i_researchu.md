# Historia researchu — IntentCoach

Data: **18.10.2026**. Audytowalny zapis źródeł, wykonanych działań i decyzji projektowych. Nie jest transkryptem prywatnego rozumowania ani pełnym przeglądem systematycznym.

## Pytanie badawcze

Uczenie priorytetów z kilku porównań, bez pisania reguł dla każdej nazwy ćwiczenia.

## Wykonane działania

1. Przeszukano literaturę o porównywaniu demonstracji, temporal alignment, feedbacku i uczeniu reprezentacji. Zapytania poniżej wykonano w ramach wspólnego przeglądu; dalsze otwarcia objęły wydawców i oficjalne projekty.
2. Zweryfikowano bliskie systemy, zamiast przyjmować, że samo zestawienie filmu trenera z użytkownikiem jest nowe.
3. Sprawdzono modalności, etykiety i dostęp do danych. Oddzielono instrukcję ćwiczenia, ocenę globalną, lokalną adnotację błędu i preferencję eksperta.
4. Opracowano hipotezę, baseline'y, ablacje, granice generyczności i wymagane podziały eksperymentalne.
5. Zaimplementowano i uruchomiono demonstrator: Bayesowski model preferencji i aktywne pytania; respondent syntetyczny. Wyniki finalnego raportu pochodzą z pliku JSON, a nie z ręcznie dobranych liczb.
6. Z jednego źródła tekstowego wygenerowano pełne warianty Markdown i HTML oraz ilustracje. Dodano przykład aplikacji na końcu raportu. Nie przeprowadzono badania rynku ani wdrożenia produktu.

## Główna decyzja projektowa

Jawnie rozdzielono tryb jednej referencji od adaptacji wymagającej dodatkowych odpowiedzi trenera.

Wspólne ograniczenie: odchylenie od jednego wzorca nie oznacza samo w sobie niebezpiecznego błędu. Proponowany system uczy reprezentację na innych danych, a nowy film służy jako referencja podczas użycia. Nie wprowadzono tabel progów dla nazwanych ćwiczeń.

## Zapytania użyte w tym kierunku

- `exercise reference video comparison explainable feedback one shot motion assessment temporal alignment 2025 2026`
- `personalized exercise coaching reference demonstration explainable feedback unseen exercises 2026`
- `action quality assessment reference video explainable feedback few shot preferences 2025 2026`
- `Deep reinforcement learning from human preferences Christiano 2017 preferences pairwise`

## Macierz dowodów i granic interpretacji

| Źródło | Ustalenie | Ograniczenie |
|---|---|---|
| [S09](https://proceedings.mlr.press/v119/koh20a.html) | Wąskie gardło pojęciowe umożliwia interwencje w pojęciach. | Nazwy pojęć wymagają nadzoru i walidacji; mogą przenosić niejawne informacje. |
| [S12](https://fit3d.imar.ro/fit3d) | Wiele ćwiczeń, 3D i segmentacja powtórzeń wspierają badanie transferu. | Opis wskazuje 47 ćwiczeń; abstrakt mówi ponad 37. Wersję i faktyczną zawartość trzeba zamrozić przed podziałem. |
| [S13](https://fit3d.imar.ro/legal) | Licencja dotyczy niekomercyjnych badań; ogranicza również trening do zastosowań komercyjnych. | Prototyp badawczy nie daje automatycznie prawa do komercjalizacji wytrenowanych wag. |
| [S14](https://andytang15.github.io/FLAG3D/) | Bogactwo klas i instrukcji wspiera pretraining i transfer. | Instrukcja działania nie jest etykietą błędu; dostęp wymaga podpisania umowy i kontaktu z autorami. |
| [S16](https://github.com/ParitoshParmar/Fitness-AQA) | Uczenie reprezentacji oraz etykiety formy stanowią mocny punkt odniesienia. | Tylko trzy ćwiczenia; wniosek o dostępie i zastosowanie niekomercyjne. |
| [S17](https://papers.nips.cc/paper/7017-deep-reinforcement-learning) | Preferencje między fragmentami trajektorii mogą nadzorować model nagrody. | W pracy magisterskiej adaptujemy model preferencji, nie deklarujemy konieczności trenowania polityki RL. |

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

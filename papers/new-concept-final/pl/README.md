# Motion-Bulbulation: dopracowana koncepcja pracy magisterskiej

Pakiet zawiera polską wersję proponowanych rozdziałów pracy i prezentację na obronę. Opisuje metodę oraz protokół jej oceny. Nie zawiera fikcyjnych wyników eksperymentów. Wersję angielską zachowano w katalogu nadrzędnym, a wcześniejszy polski szkic w `../../new-concept-updated/pl/`.

## Dokumenty

| Plik | Zawartość |
|---|---|
| [thesis.pdf](thesis.pdf) | Zbiorczy tekst po polsku: dwujęzyczna strona tytułowa i streszczenia, spis treści, wprowadzenie, problem, literatura i ocena. Rozdział i podrozdziały dotyczące architektury pominięto w tym dokumencie; osobny opis architektury pozostaje dostępny. |
| [overview.pdf](overview.pdf) | Jednostronicowy opis projektu. |
| [abstracts.pdf](abstracts.pdf) | Streszczenie polskie i angielskie. |
| [introduction.pdf](introduction.pdf) | Wprowadzenie do pracy. |
| [literature-review.pdf](literature-review.pdf) | Krytyczny przegląd literatury oparty na źródłach pierwotnych. |
| [problem-statement.pdf](problem-statement.pdf) | Założenia produktu, pytanie badawcze, hipotezy i zakres pracy. |
| [architecture.pdf](architecture.pdf) | Zwięzła architektura: osiem diagramów, opisy etapów, porównanie wariantów i wykaz algorytmów; bez równań solverów. |
| [diagrams.pdf](diagrams.pdf) | Osiem diagramów architektury i eksperymentów. |
| [evaluation.pdf](evaluation.pdf) | Dane, anotacja, kontrolowane porównania, pokrycie i definicje miar. |
| [references.pdf](references.pdf) | Bibliografia 27 publikacji, zasobów projektowych i oficjalnych źródeł implementacyjnych. |
| [defense.pptx](defense.pptx) | Edytowalna prezentacja po polsku: 20 slajdów głównych i cztery slajdy aneksu, z notatkami prelegenta. |
| [defense.pdf](defense.pdf) | Podgląd prezentacji. |
| [speaker-notes.txt](speaker-notes.txt) | Notatki do wystąpienia i odnośniki do źródeł. |
| [review-resolution.md](review-resolution.md) | Ustalenia niezależnej recenzji i sposób ich uwzględnienia. |
| [sources.json](sources.json) | Rejestr źródeł: adresy, zastosowania i daty weryfikacji. |

Tytuły cytowanych publikacji, nazwy metod i identyfikatory techniczne zachowano w oryginale. Angielskie streszczenie pozostawiono jako wymagany element dwujęzyczny.

## Decyzja architektoniczna

Proponowane MVP łączy wstępnie wytrenowany moduł estymacji pozy, wymagający kwalifikacji, wspólne cechy wzorca i dopasowanie czasowe, ograniczony model przegubowy, kinematykę odwrotną z ograniczeniami oraz lokalną optymalizację. Warianty G0, R1, V1 i O1 porównują geometrię, rekonstrukcję użytkownika, realizację celu i pełne generowanie korekty. Wykorzystanie modelu jest niezależne od stopnia rozbudowy produktu. Wejście opisowe i wizualizacja dyfuzyjna są opcjonalne.

Pierwszy model obejmuje profil przysiadu w płaszczyźnie strzałkowej i profil ruchu prawej ręki w płaszczyźnie czołowej, osadzone w 3D. Dziedziny liczbowe są inżynierskimi granicami przeszukiwania, bez potwierdzenia ich zgodności z indywidualnymi ograniczeniami anatomicznymi. Pełny anatomiczny model 3D wymaga osobnej kwalifikacji. System może odmówić wskazania korekty przy niewystarczających danych lub niedopasowaniu modelu.

Rozdział architektury ograniczono do decyzji projektowych i przepływu danych. Wcześniejsze pliki pomocnicze `pose-interface.tex`, `feature-contract.tex`, `kinematic-contract.tex` i `candidate-policy.tex` pozostają notatkami roboczymi i nie są włączane do pracy. Bibliografia osobnego dokumentu architektury zawiera tylko cytowane w nim źródła.

## Stan opracowania

Rozdziały są przygotowane do redakcji autorskiej i włączenia do pracy. Opracowanie nie stanowi ukończonej pracy eksperymentalnej ani potwierdzenia zgodności z oficjalnym szablonem uczelni. Dane promotora, termin obrony, wyniki pomiarów, przykłady działania i wnioski empiryczne pozostają do uzupełnienia. Po eksperymentach należy dodać rozdziały o implementacji, wynikach i dyskusji.

Adapter detektora, profile modelu, parametry liczbowe i protokół anotacji wymagają pilotażu. Pozyskanie ekspertów, koszt anotacji, warunki wykorzystania zasobów i wdrożenie produktu nie zostały potwierdzone. Nie zadeklarowano osiągniętej dokładności, skuteczności klinicznej ani przewagi czasu działania.

## Edytowalne źródła i generowanie plików

Dokumenty LaTeX korzystają ze wspólnych katalogów `chapters/` i `figures/` oraz plików `preamble.tex` i `bibliography.tex`. Treść rozdziałów edytuje się w `chapters/`. Plik `assets.json` zawiera polskie dokumenty nadrzędne i diagramy TikZ. Skrypt `prepare-assets.py` odtwarza je z tego pliku, zachowując rozdziały, preambułę i bibliografię. Zmiany diagramów lub dokumentów nadrzędnych należy uwzględnić również w `assets.json` przed uruchomieniem skryptu.

1. Opcjonalnie uruchom `python prepare-assets.py` w tym katalogu, aby odtworzyć dokumenty nadrzędne i diagramy.
2. Uruchom `./build-pdfs.ps1` z działającą instalacją MiKTeX. Alternatywnie skompiluj każdy dokument nadrzędny programem pdfLaTeX trzykrotnie z tego katalogu.
3. Prezentację można edytować w PowerPoint. Do jej odtworzenia służy `build-presentation.mjs` z biblioteką `@oai/artifact-tool`. Zmienna `CODEX_PRIMARY_RUNTIME_ROOT` powinna wskazywać katalog zależności środowiska, a `PRESENTATIONS_SKILL_DIR` katalog narzędzi prezentacyjnych. Skrypt `finalize-presentation.mjs` sprawdza plik PPTX przed zapisaniem wersji docelowej.

Pliki pośrednie i raporty walidacji znajdują się w `build/new-concept-final-pl/` względem głównego katalogu repozytorium. Źródła opracowania nie zależą od demonstratora POC.

## Redakcja streszczenia i wprowadzenia

Streszczenie eksponuje problem, rolę biomechaniki, kontrolowane porównanie i zakres oceny. Wprowadzenie uzasadnia badanie i przedstawia pytanie badawcze przed rozwinięciem metodyki. Redakcja korzysta ze wskazówek [The PhD People dotyczących abstraktu](https://www.thephdpeople.com/writing-your-phd/how-to-write-a-phd-abstract/) i powiązanego [poradnika wprowadzenia](https://www.thephdpeople.com/structuring-your-phd/how-to-write-a-phd-thesis-introduction/), przeczytanych 28 listopada 2026 r. Są to źródła redakcyjne, a nie dowody naukowe dotyczące metody.

Obecne streszczenie obejmuje projekt badania. Po eksperymentach wymaga uzupełnienia o zmierzone wyniki i wynikające z nich wnioski; założeń projektu nie można przedstawiać jako uzyskanych rezultatów. W samym streszczeniu nie zamieszczono miejsc do uzupełnienia ani komentarzy o stanie dokumentu.

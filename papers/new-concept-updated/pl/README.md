# Motion-Bulbulation: pierwszy kompletny pakiet koncepcji

Pakiet zawiera polskie wersje opisu projektu, wprowadzenia, przeglądu literatury, sformułowania problemu, szczegółowej architektury, protokołu oceny i zbiorczego tekstu pracy oraz dwujęzyczne streszczenia. Dołączono edytowalną polską prezentację na obronę, notatki prelegenta i podgląd PDF. Angielskie dokumenty zachowano w katalogu nadrzędnym.

Zacznij od [thesis.pdf](thesis.pdf), [architecture.pdf](architecture.pdf), [diagrams.pdf](diagrams.pdf) i [defense.pptx](defense.pptx). Poszczególne rozdziały mają osobne pliki PDF. Pakiet zawiera również edytowalne źródła LaTeX i kod generujący prezentację.

Ten szkic przeszedł niezależną recenzję przed przygotowaniem osobnego, dopracowanego pakietu w [new-concept-final/pl](../../new-concept-final/pl/README.md). Do dalszej pracy należy używać wersji końcowej. Pierwszy szkic zachowano, aby umożliwić prześledzenie procesu recenzji. Jego definicje modeli i protokołu oceny są mniej szczegółowe niż w wersji dopracowanej.

Wyniki eksperymentów nie zostały zmierzone. Rezultaty, końcowe wnioski, nazwisko promotora i termin obrony wymagają późniejszego uzupełnienia. Demonstratora POC nie potraktowano jako potwierdzonego źródła dowodów.

## Edycja i odtwarzanie

Treść znajduje się w `chapters/`, diagramy w `figures/`, a dokumenty nadrzędne w plikach `.tex`. `assets.json` przechowuje dokumenty nadrzędne i diagramy; `prepare-assets.py` odtwarza je bez zmieniania rozdziałów, preambuły i bibliografii. Przed uruchomieniem tego skryptu należy przenieść do `assets.json` ewentualne zmiany w dokumentach nadrzędnych i diagramach.

Pliki PDF generuje `./build-pdfs.ps1` z instalacją MiKTeX. Pliki pośrednie trafiają do `build/new-concept-updated-pl/`. Prezentację można edytować bezpośrednio w PowerPoint albo odtworzyć skryptami `build-presentation.mjs` i `finalize-presentation.mjs` w środowisku `@oai/artifact-tool`.

Bibliografia zachowuje oryginalne tytuły publikacji, nazwy metod i identyfikatory. Streszczenie angielskie pozostaje celowo częścią pakietu dwujęzycznego.

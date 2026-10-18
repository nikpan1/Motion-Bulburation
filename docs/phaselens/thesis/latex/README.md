# PhaseLens — manuskrypt pracy magisterskiej

`main.tex` to samodzielna polskojęzyczna praca oparta na stanie wdrożenia PhaseLens z 18.10.2026. [Gotowy PDF](phaselens-praca-magisterska.pdf) ma 38 stron A4, w tym stronę tytułową, streszczenia, spis treści, aneksy i bibliografię. Przed złożeniem na uczelni uzupełnij w `main.tex` autora, promotora, uczelnię i wydział oraz dostosuj stronę tytułową do lokalnego wzoru. Tekst nie deklaruje ukończenia badań klinicznych ani bramki Planu 4.

Skład z katalogu `docs/phaselens/thesis/latex`:

```bash
latexmk -xelatex -bibtex -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```

Wynik to `build/main.pdf`. Źródła są w `references.bib`, a każdy rozdział w osobnym pliku. Wykresy i schematy są generowane bezpośrednio przez LaTeX/TikZ z liczb wymienionych w tekstowej tabeli; żadne klatki osób ani wagi modelu nie są dołączane. Zestawienia liczb odwołują się do wersjonowanych raportów dowodowych P2–P4 i lokalnych, ignorowanych przez Git artefaktów przebiegów. [Abstrakt w Markdown](../../abstrakt-rozwiazania.md) i [HTML](../../abstrakt-rozwiazania.html) opisuje gotowy pipeline; [32-sekundowy film](../../visualization/phaselens-demo.mp4) przedstawia jego syntetyczną wizualizację.

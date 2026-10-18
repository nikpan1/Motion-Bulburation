# Decyzja 0001: wybór PhaseLens

**Data:** 18.10.2026  
**Status:** zaakceptowana przez autora projektu.

## Kontekst

Przygotowano dziesięć koncepcji pracy magisterskiej. Druga seria koncentruje się na porównaniu demonstracji ćwiczenia z wykonaniem użytkownika i generycznym, wyjaśnialnym feedbacku. Autor projektu wskazał koncepcję szóstą jako kierunek dalszej implementacji.

## Decyzja

Rozwijamy **06. PhaseLens**: dopasowanie faz ruchu, oddzielna analiza różnic wykonania i czasu oraz lokalne dowody uzasadniające informację zwrotną. W dokumentacji i kodzie używamy nazwy `PhaseLens` / `phaselens`.

Publikujemy oba zestawy raportów w `docs`, zachowując pełne Markdown i HTML, historie researchu, źródła, wizualizacje oraz demonstratory. Główny README i katalog dokumentacji prowadzą przede wszystkim do wybranej koncepcji.

## Konsekwencje

- Pozostałe dziewięć koncepcji pozostaje archiwum rozważonych możliwości.
- Kolejne zadania implementacyjne dotyczą PhaseLens; inne mechanizmy mogą być rozważone osobno, jeśli pomogą odpowiedzieć na główne pytanie badawcze.
- Pierwszy etap aplikacji to analiza dwóch zapisanych nagrań, nie system czasu rzeczywistego.
- Istniejący demonstrator DTW stanowi punkt wyjścia algorytmicznego; nie jest pełną implementacją analizy RGB.
- Raporty zachowują historyczne rekomendacje i hipotezy. Niniejszy dokument zapisuje późniejszy wybór autora.
- Publikacja materiałów w repozytorium nie zmienia jego widoczności ani nie uruchamia publicznego hostingu.

## Materiały

- [Raport PhaseLens](../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md).
- [Zakres kolejnego etapu](../phaselens/README.md).
- [Wszystkie raporty](../README.md).

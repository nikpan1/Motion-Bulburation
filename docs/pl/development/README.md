# Proces tworzenia projektu

[English](../../en/development/README.md)

Aktualizuj obie wersje językowe przy każdej zmianie planu. Zachowuj te same identyfikatory etapów i kroków.

Plan prowadzi od opracowania podstaw badania w S1 do minimalnej implementacji w S2. Punktem wyjścia jest [koncepcja funkcjonalna](../concept.md). Dokumenty badawcze i specyfikacje znajdują się w `docs/`, a implementacja i generowane wyniki w miejscach wskazanych dla danego etapu.

## Tryb wykonania S2

14 listopada 2026 r. autor zastąpił wymóg AI-DLC dla S2 bezpośrednią, kolejną implementacją przez subagentów. Wykonuj każde zadanie S2, sprawdzaj wynik lokalnie i twórz osobny commit dla tego zadania. Działaj samodzielnie bez oczekiwania na rutynowe decyzje użytkownika. Poniższe instrukcje AI-DLC obowiązują dopiero po ponownym jawnym zleceniu tego trybu; nie blokują tego przebiegu S2.

## Instrukcja AI-DLC dla agenta AI

1. Gdy użytkownik zleci wykonanie kroku z tego planu, samodzielnie uruchom skill `$aidlc`. Przekaż identyfikator kroku, oczekiwany wynik, kryterium ukończenia i powiązane dokumenty.
2. Przeprowadź proces w zleconym zakresie. W S2 stosuj [audyt samodzielności i zasady wykonania](autonomous-execution.md), aby rozstrzygać powierzone wybory techniczne bez ponownych pytań i zapisywać decyzje wykraczające poza ten zakres. Przed obietnicą pracy bez nadzoru sprawdź rzeczywiste ustawienia procesu; zachowaj obowiązkowe zatwierdzenia człowieka.
3. Korzystaj ze specyfikacji w `docs/en/` i aktualizuj odpowiadające dokumenty w `docs/pl/`, uwzględniając zmiany autora po polsku. Sprawdź wynik według kryterium ukończenia kroku i zapisz jego lokalizację oraz rezultat weryfikacji w polu „Dowód wykonania” lub w [szablonie etapu](stage-template.md).

## S1. Zdefiniowanie problemu i rozpoznanie rozwiązania

| Krok | Status | Zależność | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- | --- |
| S1.1 | Done | Brak | [Problem badawczy](../problem.md) | Dokument wyjaśnia, kogo dotyczy problem, w jakiej sytuacji się pojawia i czego ta osoba potrzebuje się dowiedzieć z nagrania ćwiczenia. Określa cel oraz zapisuje założenia i otwarte pytania. |
| S1.2 | Done | S1.1 | [Wstępny abstrakt](../abstract.md) | Abstrakt zwięźle przedstawia problem, cel i oczekiwany wkład. Ewentualne podejście opisuje jako robocze i pozostawia otwarte decyzje zapisane w S1.1. |
| S1.3 | Done | S1.1, S1.2 | [Pipeline i architektura](../architecture.md) | Szkic pokazuje, jak system przechodzi od nagrań ćwiczeń do wskazówek, jakie elementy biorą w tym udział i jakie dane sobie przekazują. Wskazuje też, na którym etapie model biomechaniczny może wpłynąć na wynik. Wybór technologii pozostaje otwarty. |
| S1.4 | Done | S1.3 | [Przegląd literatury](../literature-review.md) i [bibliografia](../references.bib) | Przegląd odsyła do istotnych publikacji i dokumentacji systemów, porównuje ich podejścia do analizy ruchu i generowania wskazówek oraz wskazuje ustalenia i otwarte pytania, które mogą wpłynąć na szkic z S1.3. |

Do wstępnego abstraktu można wrócić w miarę postępów prac nad badaniem.

S1.3 i S1.4 ukończono jako wstępne analizy 14 listopada 2026 r. Dokumenty zawierają proponowany przepływ danych, odpowiedzialności komponentów, podsumowania źródeł i konsekwencje dla architektury. Zakres weryfikacji źródeł zapisano w przeglądzie. Wyniki stanowią materiał do kolejnej rozmowy o rozwiązaniu.

## S2. Minimalny proof of concept

Aktualny stan uruchomienia i ewentualne blokady wykonania zapisano w [notatce wykonania](execution-note.md).

Status etapu to `Planned`. [Specyfikacja implementacyjna S2](s2-poc.md) zawiera 26 zadań z zależnościami, wynikami, sposobem sprawdzenia i miejscem na dowód wykonania. S2.1 do S2.20 tworzą jeden kompletny pipeline; S2.21 do S2.26 dodają alternatywne komponenty i kontrolowane porównania.

Celem jest lokalny eksperyment od nagrania do wskazówek na pobranej próbce przysiadów. Porównuje analizę geometryczną, rekonstrukcję z gotowymi modelami OpenSim, walidację korekt i dwie metody dopasowania czasowego. [Specyfikacja wariantów technicznych](../technical-variants.md) wskazuje estymatory pozy, pliki modeli, adaptery oraz eksperymenty komponentowe i całego procesu. Końcowy raport pozwoli podjąć decyzję o kontynuowaniu lub zmianie podejścia; własny model ciała pozostaje późniejszą możliwością.

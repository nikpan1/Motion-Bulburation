# Proces tworzenia projektu

[English](../../en/development/README.md)

Aktualizuj obie wersje językowe przy każdej zmianie planu. Zachowuj te same identyfikatory etapów i kroków.

Etap obejmuje zdefiniowanie problemu badawczego, przygotowanie wstępnego abstraktu, naszkicowanie rozwiązania i przegląd dotychczasowych prac. Punktem wyjścia jest [koncepcja funkcjonalna](../concept.md). Prace i dokumenty tego etapu pozostają w `docs/`.

## Instrukcja AI-DLC dla agenta AI

1. Gdy użytkownik zleci wykonanie kroku z tego planu, samodzielnie uruchom skill `$aidlc`. Przekaż identyfikator kroku, oczekiwany wynik, kryterium ukończenia i powiązane dokumenty.
2. Przeprowadź proces w zleconym zakresie. Przedstaw użytkownikowi decyzje wymagające jego udziału.
3. Pracuj w `docs/en/` i aktualizuj odpowiadające pliki w `docs/pl/`, uwzględniając zmiany wprowadzone przez autora po polsku. Sprawdź dokument według kryterium ukończenia kroku i zapisz jego lokalizację oraz wynik sprawdzenia, korzystając z [szablonu etapu](stage-template.md).

## S1. Zdefiniowanie problemu i rozpoznanie rozwiązania

| Krok | Status | Zależność | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- | --- |
| S1.1 | Done | Brak | [Problem badawczy](../problem.md) | Dokument wyjaśnia, kogo dotyczy problem, w jakiej sytuacji się pojawia i czego ta osoba potrzebuje się dowiedzieć z nagrania ćwiczenia. Określa cel oraz zapisuje założenia i otwarte pytania. |
| S1.2 | Done | S1.1 | [Wstępny abstrakt](../abstract.md) | Abstrakt zwięźle przedstawia problem, cel i oczekiwany wkład. Ewentualne podejście opisuje jako robocze i pozostawia otwarte decyzje zapisane w S1.1. |
| S1.3 | Done | S1.1, S1.2 | [Pipeline i architektura](../architecture.md) | Szkic pokazuje, jak system przechodzi od nagrań ćwiczeń do wskazówek, jakie elementy biorą w tym udział i jakie dane sobie przekazują. Wskazuje też, na którym etapie model biomechaniczny może wpłynąć na wynik. Wybór technologii pozostaje otwarty. |
| S1.4 | Done | S1.3 | [Przegląd literatury](../literature-review.md) i [bibliografia](../references.bib) | Przegląd odsyła do istotnych publikacji i dokumentacji systemów, porównuje ich podejścia do analizy ruchu i generowania wskazówek oraz wskazuje ustalenia i otwarte pytania, które mogą wpłynąć na szkic z S1.3. |

Do wstępnego abstraktu można wrócić w miarę postępów prac nad badaniem.

S1.3 i S1.4 ukończono jako wstępne analizy 14 listopada 2026 r. Dokumenty zawierają proponowany przepływ danych, odpowiedzialności komponentów, podsumowania źródeł i konsekwencje dla architektury. Zakres weryfikacji źródeł zapisano w przeglądzie. Wyniki stanowią materiał do kolejnej rozmowy o rozwiązaniu.

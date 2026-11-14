# Proces tworzenia projektu

[English](../../en/development/README.md)

Aktualizuj obie wersje językowe przy każdej zmianie planu. Zachowuj te same identyfikatory etapów i kroków.

Obecnym celem jest zdefiniowanie problemu, którym ma się zająć Motion-Bulbulation, i przygotowanie wstępnego abstraktu pracy. Potraktuj [koncepcję funkcjonalną](../concept.md) jako punkt wyjścia do rozważenia możliwych podejść. Wybór rozwiązania pozostaje otwarty. Prace i dokumenty tego etapu ogranicz do `docs/`.

## Instrukcja AI-DLC dla agenta AI

1. Gdy użytkownik zleci wykonanie kroku z tego planu, samodzielnie uruchom skill `$aidlc`. Przekaż identyfikator kroku, oczekiwany wynik, kryterium ukończenia i powiązane dokumenty.
2. Przeprowadź proces w zleconym zakresie. Przedstaw użytkownikowi decyzje wymagające jego udziału.
3. Pracuj w `docs/en/` i aktualizuj odpowiadające pliki w `docs/pl/`, uwzględniając zmiany wprowadzone przez autora po polsku. Sprawdź dokument według kryterium ukończenia kroku i zapisz jego lokalizację oraz wynik sprawdzenia, korzystając z [szablonu etapu](stage-template.md).

## S1. Zdefiniowanie problemu i przygotowanie abstraktu

| Krok | Status | Zależność | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- | --- |
| S1.1 | In progress | Brak | [Problem badawczy](../problem.md) | Dokument wyjaśnia, kogo dotyczy problem, w jakiej sytuacji się pojawia i czego ta osoba potrzebuje się dowiedzieć z nagrania ćwiczenia. Określa cel oraz zapisuje założenia i otwarte pytania. |
| S1.2 | In progress | S1.1 | [Wstępny abstrakt](../abstract.md) | Abstrakt zwięźle przedstawia problem, cel i oczekiwany wkład. Ewentualne podejście opisuje jako robocze i pozostawia otwarte decyzje zapisane w S1.1. |

Oba szkice są dostępne do przejrzenia. Abstrakt zostanie dopracowany po uzgodnieniu problemu badawczego.

# Proces tworzenia projektu

[English](README.md)

Aktualizuj obie wersje językowe przy każdej zmianie planu. Zachowuj te same identyfikatory etapów i kroków.

Ten wstępny plan dzieli [koncepcję funkcjonalną](../concept.md) na etapy budowy i oceny pierwszego prototypu. Proponowany zakres początkowy obejmuje jedno ćwiczenie i niewielki zestaw par nagrań. Wybór ćwiczenia, zasady określania dopuszczalnych różnic w wykonaniu oraz kryteria oceny ustalimy w etapie S1.

## Jak korzystać z planu

- Skorzystaj z [szablonu etapu](stage-template.md), gdy etap wymaga osobnej specyfikacji. Zachowaj identyfikatory etapów i kroków, aby można było się do nich odwoływać przy zapisywaniu zależności i wyników weryfikacji.
- Rozpocznij krok po spełnieniu jego warunków wstępnych. Zapisuj otwarte decyzje i używaj statusu `Blocked`, gdy brak decyzji lub danych wejściowych uniemożliwia pracę.
- Oznacz krok jako `Done` po spełnieniu kryterium ukończenia i zapisaniu wyniku weryfikacji. Etap jest ukończony, gdy ukończono wszystkie wymagane kroki.

## Implementacja z AI-DLC

1. W Codexie użyj `$aidlc` i opisz zmianę. Podaj identyfikator kroku, odnośnik do jego specyfikacji, oczekiwany wynik i kryterium ukończenia.
2. Przejrzyj zaproponowany plan i przejdź przez implementację oraz weryfikację zgodnie z procesem AI-DLC. Oceń wynik według kryterium ukończenia kroku.
3. Zapisz w dokumencie etapu wynik weryfikacji i odnośnik do tego, co powstało, a następnie oznacz krok jako `Done`.

## Etapy

Wszystkie kroki mają początkowo status `Planned`. Każdy kolejny etap korzysta z wyników poprzedniego.

### S1. Określenie pierwszego ćwiczenia i przypadków do oceny

| Krok | Działanie | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- |
| S1.1 | Wybierz wariant ćwiczenia i określ sposób jego wykonania. | Opis ćwiczenia z fazami ruchu i istotnymi różnicami w wykonaniu. | Opis wskazuje, które różnice mogą uzasadniać korektę, a które mieszczą się w dopuszczalnej zmienności wykonania. |
| S1.2 | Określ wymagania wobec nagrań i przygotuj przykładowe pary. | Wytyczne dotyczące nagrywania i przykłady z oczekiwanymi wynikami. | Przykłady obejmują różnicę, która może wymagać korekty, dopuszczalną różnicę w wykonaniu oraz materiał, który nie pozwala na wiarygodne porównanie. |
| S1.3 | Określ, jak ocenić informację zwrotną systemu. | Kryteria oceny porównania, sugestii i wyjaśnień. | Osoba oceniająca może zastosować kryteria do każdego przykładu z S1.2. |

### S2. Porównanie ruchu na nagraniach

| Krok | Działanie | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- |
| S2.1 | Sprawdź, czy każde nagranie pokazuje ruch potrzebny do porównania. | Ocena nagrań i uzasadnienie w przypadku niewystarczającego materiału. | Ocena wskazuje, czego brakuje w przykładzie, który nie pozwala na porównanie. |
| S2.2 | Oszacuj ruch i dopasuj odpowiadające sobie fazy ćwiczenia. | Dopasowane fazy i obserwacje dotyczące różnic w ruchu. | Osoba oceniająca może powiązać zgłoszoną różnicę z odpowiadającymi sobie momentami obu nagrań, także wtedy, gdy ćwiczący poruszają się w różnym tempie. |

### S3. Przygotowanie i przedstawienie informacji zwrotnej

| Krok | Działanie | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- |
| S3.1 | Wybierz różnice uzasadniające informację zwrotną i sprawdź proponowane korekty względem zakresów ruchu stawów w modelu. | Korekty uporządkowane według priorytetu i powiązane z obserwacjami oraz wynikami sprawdzenia. | Każda zwrócona korekta odnosi się do określonego kryterium wykonania ćwiczenia i mieści się w zakresach ruchu stawów przyjętych w modelu. |
| S3.2 | Przedstaw informację zwrotną i wyróżnij odpowiedni fragment ruchu. | Sugestie z wizualnym porównaniem lub komunikat wyjaśniający brak sugestii. | Osoba oceniająca może ustalić, kiedy, gdzie i dlaczego wprowadzić korektę w przypadku, który jej wymaga, oraz odróżnić dopuszczalną różnicę w wykonaniu od niewystarczającego materiału. |

### S4. Ocena prototypu

| Krok | Działanie | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- |
| S4.1 | Uruchom prototyp na przypadkach do oceny i sprawdź wyniki według kryteriów z S1. | Wyniki dla każdego przypadku wraz z obserwacjami. | Dla każdego przypadku zapisano wynik i wyjaśniono ewentualne różnice względem oczekiwań. |
| S4.2 | Podsumuj ograniczenia i zdecyduj, co dopracować w następnej kolejności. | Podsumowanie oceny i dalsze kroki uporządkowane według priorytetu. | Każdy proponowany krok wynika z zaobserwowanego ograniczenia lub otwartej decyzji. |

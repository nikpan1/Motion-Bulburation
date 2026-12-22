# Plan pracy i zasady realizacji historyjek

**Etap obecny** · Ustalenie wymagań. Plan i [historyjki](HISTORYJKI.md) są w repozytorium lokalnym. [Cel pracy](START.md) wyznacza zakres. [Raport o SDD](Raport-SDD.pdf) zawiera rekomendację do rozważenia. GitHub Projects i automatyzacja zostały odłożone.

## Kolejność prac

| Etap | Zakres | Warunek zakończenia |
| --- | --- | --- |
| A · Przygotowanie | A01–A06 | Zatwierdzono wymagania, historyjki, sposób pomiaru, zakres danych i uprawnienia AI. |
| B · Porównanie | B01–B05 | Potrafimy rozróżnić istotną różnicę, brak danych i brak podstaw do korekty. |
| C · Wskazówki | C01–C06 | Oba warianty dostarczają sprawdzalnych uzasadnień. Zmiana przewidywana jest wyraźnie odróżniona od obserwacji. |
| D · Ocena | D01–D05 | Powstało odtwarzalne porównanie, opis ograniczeń i wnioski poparte wynikami. |
| X · Opcje | X01–X02 | Każde rozszerzenie wymaga osobnego uzgodnienia. Nie blokuje ukończenia A–D. |

Na początek spisujemy A01 na jednej stronie. Po ustaleniu pytania można równolegle zweryfikować literaturę (A02) i próbkę danych (A03). Kod aplikacji powstaje po A06. Ukończenie prac badawczych wymaga rzeczywistych danych i ocen.

## Podział odpowiedzialności po uruchomieniu GitHub Projects

- **Lokalny Git** przechowuje pełny plan, treść historyjek, zależności, kryteria odbioru i uzgodnioną wersję wymagań. Zachowujemy stabilne ID, również przy zmianie tytułu. Każda zmiana zakresu zaczyna się lokalnie i wymaga aktualizacji powiązanego zgłoszenia.
- **GitHub Issue** powstaje dopiero przy wyborze historyjki do wykonania. **Projects** pokazuje bieżący stan wybranych zgłoszeń. Jeden identyfikator odpowiada jednemu zgłoszeniu, jednej gałęzi i jednemu PR. Po ponownym uruchomieniu AI odnajduje istniejące elementy po ID.
- **Autor** zatwierdza wymagania, rozstrzyga kwestie naukowe, ocenia i scala PR. AI może zaproponować kryteria i przygotować materiał do decyzji, ale nie może zatwierdzić własnej hipotezy ani uzupełnić brakujących ocen eksperckich.

## Przyszły cykl pracy AI

1. Odczytaj zatwierdzoną wersję historyjek. Sprawdź bieżącą gałąź domyślną, wcześniejsze zgłoszenia i otwarte PR. Jeśli wersja lokalna i opublikowana się różnią, wstrzymaj publikację do wyjaśnienia.
2. Wybierz pierwszą dopuszczoną do realizacji historyjkę, której zależności zostały spełnione. Decyzję człowieka potwierdza zapis autora, a zmianę kodu potwierdza scalony PR. Pomiń pozycje opcjonalne bez odrębnej zgody.
3. Znajdź lub utwórz Issue z ID w tytule. Wpisz cel, zależności, kryteria, sposób testowania i granice zakresu. Sprawdź obecność na tablicy przed rozpoczęciem zadania. Repozytorium jest publiczne. Nie zamieszczaj nagrań, danych osobowych, sekretów ani nieopublikowanych ocen uczestników.
4. Utwórz osobną gałąź `codex/<id>-<opis>` z aktualnej gałęzi domyślnej. Wprowadź tylko zmiany potrzebne do tej historyjki. Uruchom testy powiązane z kryteriami i zapisz ich rzeczywiste wyniki.
5. Otwórz PR do gałęzi domyślnej. Dodaj `Closes #<numer>`, ID historyjki, opis zmiany, wyniki testów, ograniczenia i prośbę o przegląd do `@nikpan1`. Gdy PR otwiera konto automatyzacji, poproś też o recenzję właściciela. Własny PR wymaga innego kanału powiadomienia, np. raportu Codexa z linkiem.
6. **Po otwarciu PR przejdź do kolejnej niezależnej historyjki.** Sprawdź zależności, wspólne pliki, kontrakty i ryzyko konfliktów z otwartymi zmianami. Nie opieraj nowej gałęzi na niescalonym PR. Jeśli nic nie jest gotowe, zakończ przebieg z opisem blokady.
7. Poprawki do recenzji trafiają do tej samej gałęzi. Nie scalaj własnych zmian. Po scaleniu sprawdź zamknięcie Issue i stan tablicy. Zamknięcie PR bez scalenia nie kończy historyjki.

**Przykład.** Po scaleniu B01 można otworzyć PR do B02 i rozpocząć B03, jeżeli zmiany są niezależne. B04 wymaga scalenia obu. Przy wspólnym interfejsie najpierw uzgadniamy jego kształt.

## Wzór zgłoszenia

```markdown
[B02] Wyjaśnij, dlaczego nie można ocenić zgięcia kolana

Jako osoba ćwicząca chcę wiedzieć, czy na filmie widać dość, by ocenić ruch.
Zależność B01. Podstawa HISTORYJKI.md, B02, wersja <commit>.

- [ ] Zasłonięte kolano powoduje komunikat o braku danych.
- [ ] Wynik nie zawiera oceny poprawności ani zalecenia dla tego kolana.
- [ ] Widoczne kolano w próbie kontrolnej przechodzi kontrolę widoczności.

Dowód odbioru obejmuje wynik testu dla obu prób i przykładowy komunikat.
Poza zakresem pozostaje ocena techniki całego przysiadu.
```

## Przed włączeniem automatyzacji

Do uzgodnienia pozostają utworzenie i widoczność tablicy, publikacja lokalnej wersji, konto wykonawcze, dostęp do Projects oraz wyzwalacz pracy. Próbę przeprowadzimy na jednej zatwierdzonej historyjce. Sprawdzimy ponowne uruchomienie bez duplikatów, widoczność zgłoszenia, powiadomienie o PR i blokowanie zależnych zadań. Dopiero wtedy włączymy kolejne przebiegi.

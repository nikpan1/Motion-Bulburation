# Recenzja w świeżym kontekście i dopracowanie koncepcji

Aktualizacja redakcyjna: streszczenie i wprowadzenie uwzględniają uwagi autora. Rozdział architektury zachowuje diagramy i wybór metod, natomiast szczegółowe równania i specyfikacje pomocnicze nie są już włączane do tekstu. Poniższa tabela dokumentuje wcześniejszą recenzję, a nie obecną objętość rozdziału.

Niezależny recenzent przeanalizował komplet rozdziałów pierwszego szkicu, rejestr źródeł, diagramy i kod prezentacji bez ich modyfikowania. Po recenzji wygenerowano osobny, dopracowany pakiet. Poniżej przedstawiono polskie tłumaczenie ustaleń tej recenzji.

| Ustalenie | Rozwiązanie w wersji końcowej |
|---|---|
| Model biomechaniczny był zbyt mało szczegółowo określony. | Dodano dwa jawne profile płaskie osadzone w 3D, dziedziny współrzędnych, konwencję układu ciała, równania kinematyki prostej, aktywne punkty i nierówności zachowania ruchu. Granice określono jako ustawienia inżynierskie, bez nadawania im statusu ograniczeń klinicznych. |
| Zgodność detektora z modułem estymacji 3D była jedynie wymieniona. | Dodano mapowanie wszystkich 17 stawów docelowych, reguły pewności punktów zastępczych, wybór wag i konfiguracji, normalizację, obsługę braków przed estymacją 3D oraz wymagane porównanie z oficjalnym modułem wejściowym Halpe. |
| Rekonstrukcja mogła zmieniać cel referencyjny między wariantami. | Ustalono niezmienne wspólne wartości cech wzorca i ich skrót. W porównaniu głównym rekonstrukcja zmienia wyłącznie stan użytkownika. Rekonstrukcję obu nagrań wydzielono jako rozszerzenie. |
| Siła propozycji w wariancie bazowym i V1 była nieokreślona. | Dodano skończony zbiór wielkości zmian cech, okna utrzymywania odchylenia, deterministyczną kolejność oraz funkcję celu realizacji propozycji V1 z kryteriami akceptacji błędu resztowego. |
| Porównywalne pokrycie nie miało definicji operacyjnej. | Określono ocenę rankingową, mianowniki, siatkę osiągalnego pokrycia, główny punkt 25% i postępowanie przy braku propozycji. Uczestników nie usuwa się w sposób ukryty w celu uzyskania korzystniejszej precyzji. |
| Równaniom brakowało skalowania i szczegółów solvera. | Zdefiniowano odporną funkcję straty, dodatnie dolne granice skal, poprawność DTW, normalizację współrzędnych i pochodnych, węzły splajnu, obwiednię końców przedziału, deterministyczne punkty startowe i znaczenie wariantu bez korekty. |
| Diagramy wizualizacji opcjonalnej i eksperymentów sugerowały błędne zależności. | Dodano obowiązkową deterministyczną ścieżkę wyniku i bezpośrednie połączenia oceny z każdym niezależnym wariantem. Połączenia opcjonalnego opisu nie przecinają już ścieżek wymaganych wejść. |
| Synteza literatury wymagała dokładniejszego porównania. | Dodano zestawienie najbliższych metod oraz literaturę dotyczącą ograniczeń stawowych zależnych od pozy. Zachowano warunkowe sformułowanie luki badawczej zamiast deklaracji bezprecedensowego generowania wskazówek. |
| Wierność wyjaśnień mogła wykazywać efekt sufitowy wynikający z szablonów. | Oddzielono audyt obliczeniowy od zrozumiałości i usunięto założenie, że wykorzystanie modelu automatycznie zwiększa wierność wyjaśnień szablonowych. |
| Recenzent podejrzewał błąd składni w napisie prezentacji. | Walidacja składni Node zakończyła się powodzeniem. Oryginalny znak był znakiem prim Unicode, a nie apostrofem kończącym napis. Dla czytelności w źródle końcowym użyto jawnego wyrażenia ASCII w podwójnych cudzysłowach. |
| Układ pierwszego szkicu i obsługa etykiet cytowań wymagały poprawek. | Skrócono opis projektu, usunięto powielone definicje etykiet cytowań z dokumentów zawierających bibliografię i ponownie wygenerowano wszystkie pliki wynikowe. |

## Elementy wymagające weryfikacji empirycznej

Zrecenzowany pakiet jest projektem badań. Nie stanowi zaimplementowanego ani zwalidowanego systemu oceny ruchu. Kwalifikacja modułu wejściowego, adekwatność modelu, wrażliwość na granice przeszukiwania, zgodność anotacji, osiągalne pokrycie i rzeczywista korzyść dla użytkownika wymagają pomiaru. Profile płaskie celowo ograniczają zakres pierwszych wniosków. Pełna rekonstrukcja 3D i indywidualne ograniczenia anatomiczne wymagają dodatkowych decyzji modelowych i dowodów. Rozbudowany produkt i opcjonalne moduły uczone pozostają warunkowymi kierunkami rozwoju.

Pierwszy pakiet pozostaje dostępny do porównania. Slajdy wyników i wniosków zawierają jawne miejsca do uzupełnienia po eksperymentach.

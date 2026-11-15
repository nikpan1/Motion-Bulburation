# Wyniki S4

[English](../../en/development/s4-results.md)

S4 przedstawia jedną wskazówkę z najwyżej ocenionej propozycji, dla której zweryfikowano dowody. Otwiera oceniony fragment w obu nagraniach i pokazuje oszacowane porównanie oraz efekt symulacji w rozwijanych szczegółach. Gdy punkt 2D jest dostępny, nakładka zaznacza omawiane kolano. Pozostałe wybrane wskazówki można otwierać osobno.

## Dowody i odtwarzanie

- [Zamrożona baza](../../../configs/s4/baseline.json) łączy siedem oryginalnych plików renderera i przeglądarki, dziewięć zapisanych warunków, skróty protokołu i dowodów oraz skróty i granice klatek oryginalnych klipów. Odtworzono w Git skróty oryginalnych plików i wyeksportowano [panel S3](../../../data/poc/s4-baseline-viewer/index.html) z zarchiwizowanymi plikami interfejsu.
- Generowanie S4 korzysta z zapisanych danych S3. Sprawdza skróty, łańcuch źródeł, pomiary kolana w dopasowanych chwilach, wybraną zmianę modelu i dokładne czasy obu klipów. [Zapis głównej wskazówki](../../../data/poc/runs/s4/PM_038-r018-c18/P1-K1-linear.json) zawiera identyfikatory przedziału i propozycji, skróty źródeł i wskaźniki JSON.
- Na czterech demonstracyjnych nagraniach w dziewięciu warunkach uzyskano pięć wskazówek, trzy niedostępne dopasowania i jedno poprawne porównanie bez przedziału spełniającego kryteria. Ponowne wygenerowanie 66 historycznych warunków P4 dało 29 wyników ze wskazówką, 32 niedostępne dopasowania, cztery wyniki z niewystarczającymi danymi i jedno porównanie bez przedziału spełniającego kryteria. Są to wyniki techniczne z dotychczasowych nagrań rozwojowych.
- [Test przeglądarkowy S4](../../../data/poc/runs/s4/browser-check.json) sprawdził dokładną chwilę w obu ujęciach, odtwarzanie do zapisanej granicy fragmentu, zmianę języka, dodatkowe wskazówki, wstrzymane dopasowanie i powrót do zapisanego odnośnika. Osobne testy syntetyczne objęły niejednoznaczną fazę, niewystarczającą poprawę, niespójne dowody i błąd przetwarzania.

## Przegląd jakościowy

| Nagranie i porównanie | Co widać w wyniku | Wprowadzona zmiana |
| --- | --- | --- |
| `r018-c18`, P1/K1 liniowe | Lewe kolano, mniejsze zgięcie blisko dołu. Zestawione klatki pokazują niską pozycję w obu nagraniach. Zapisana średnia zmienia się z 77,7° do 66,3° wobec 49,4° we wzorcu. | Wskazówka o ruchu pojawia się jako pierwsza. Średnie i osobna maksymalna zmiana współrzędnej o 12° są w szczegółach. W porównanych klatkach widać zaznaczone kolano, gdy punkt jest dostępny. |
| `r018-c18`, P2/K2 liniowe | Prawe kolano, mniejsze zgięcie blisko dołu. To porównanie daje 98,2°, 86,8° i 64,6° dla modelowego kąta stawu. | Przegląd pokazuje rozbieżność dla jednego nagrania. Wyniki zachowują swoje metody i definicje pomiaru. |
| `r019-c17`, P1/K1 liniowe | Większe zgięcie prawego kolana podczas opuszczania. Sekwencja pokazuje przejście od postawy stojącej do zgiętych kolan. W szerokim kadrze trudniej samodzielnie rozpoznać stronę. | Dwa klipy prowadzą do właściwego fragmentu, a nakładka zaznacza kolano, gdy jest dostępna obserwacja 2D. |
| `r002-c17`, P1/K1 liniowe | Mniejsze zgięcie lewego kolana blisko dołu. Dodatkowa wskazówka dla prawego kolana dotyczy około 0,07 s. | Krótką wskazówkę pozostawiono na liście osobno sprawdzonych zmian z propozycją zatrzymania obrazu lub zwolnienia odtwarzania. |
| `r015-c18`, P1/K1 liniowe i DTW | Główna wskazówka liniowa dotyczy drugiej połowy wstawania. DTW kończy porównanie bez przedziału spełniającego kryteria. W pozostałych klipach występuje osobny przypadek braku dopasowania. | W uzasadnionej danymi części wstawania wskazówka mówi „utrzymaj prawe kolano nieco bardziej zgięte”. Zakończone porównanie i brak dopasowania mają odrębne komunikaty. |

[Porównane klatki](../../../data/poc/runs/s5/browser/review-stills.jpg) pomagają ocenić fazę ruchu. Widoczna pozycja ciała i zapisy pozwalają na kontrolę redakcyjną i techniczną. Wybór strony zależy od estymatora i modelu, a krótkie przedziały mogą być trudne do wykorzystania.

## Badanie i wdrożenie

Zamrożony protokół zakłada 24 polskojęzycznych odbiorców. Należy zrównoważyć kolejność paneli i rotować sceny ze wskazówką i bez niej, tak aby każda osoba widziała jedną wersję danej sceny. Przed otwarciem dowodów należy zapytać o stronę, kierunek, czas i powód. Przy braku wskazówki należy zapytać o przyczynę i dopuszczalne wnioski o ruchu. Klucz odpowiedzi stanowią zamrożone dowody. Cztery elementy wskazówki są oceniane łącznie, a czas dojścia do fragmentu, subiektywna użyteczność i błędne interpretacje osobno. Dwoje niezależnych recenzentów przysiadu oceniłoby trafność wskazówek na tych samych klipach. [Specyfikacja etapu](s4-user-explanations.md) podaje progi zmiany ustawienia domyślnego.

S4 jest włączone w demonstracji i pozostaje opcjonalne dla standardowych eksportów S3. Lokalna ocena jakościowa wskazała konkretne poprawki sformułowań i nawigacji. Pilotaż z uczestnikami i niezależna ocena przysiadów pozostają otwarte, więc poprawa zrozumienia i trafność wskazówek są nierozstrzygnięte.

---
title: "Uczony feedback — implementacja pierwszej iteracji"
date: "2026-10-03"
status: "działający prototyp syntetyczny; bez walidacji eksperckiej"
code: "../prototype/assessment/"
references: ["Feedback-concept.md", "../abstract.md", "M1-protocol.md"]
---

# Wynik

Zaimplementowano [moduł assessment](../prototype/assessment/README.md) w Pythonie: uczoną konwolucję czasową, nadzorowane pojęcia, addytywną ocenę przez pojęcia, bank zaakceptowanych przykładów TRAIN, dobór na DEV, kalibrację na osobnych osobach, abstencję, interwencje i renderer tekstu. [Raport demonstracji](../prototype/outputs/feedback-final/report.md) oraz [przykład wielu powodów](../prototype/outputs/feedback-final/reports/test_00_4/report.md) są odtwarzalne przez CLI.

Program nie zawiera reguł definiujących poprawność przysiadu poprzez progi kątów. Uczy granice pojęć z adnotacji; wspólne progi wyboru feedbacku są dobierane na DEV i CALIBRATION. Znaczenie i kierunek pojęcia są opisane w wersjonowanym pakiecie. Końcowa ocena nie ma bezpośredniego dostępu do szkieletu. Wyzerowanie pojęcia dostarcza sprawdzalnej interwencji w modelu, nie przyczynowego wyjaśnienia zachowania człowieka.

## Sprawdzenie

Demonstracja: 140 powtórzeń, 28 syntetycznych osób, rozłączne podziały. W teście sześciu osób oceniono 86,7% sekwencji; precision powodów 1,00, recall 0,80 z abstencją liczoną jako niewykrycie; średni błąd oceny 0,529 pkt na skali 0–100. Regresja bez pojęć osiągnęła 0,533 pkt. Liczby sprawdzają przepływ obliczeń na skonstruowanym problemie; nie uzasadniają przewagi badawczej ani jakości oceny ludzi. Metryki są agregowane po osobach.

Przygotowano testy izolacji TEST i referencji, podziałów uczestników, interwencji w ocenę, czasu i amplitudy, nieznanego wariantu, braków, serializacji oraz przeniesienia odrzuconych klatek z korektora. Wyniki, wagi, hashe danych/kodu i konfiguracja są zapisywane do JSON. Wykresy pokazują pojęcia i przedziały na oryginalnej osi czasu.

## Granice implementacji

To pierwsza iteracja z sekcji 7 koncepcji: jedno syntetyczne ćwiczenie i ręczne granice faz. Bank jest reprezentowany średnią, a nie wielomodalnym rozkładem. Nie ma jeszcze automatycznych faz, eksperckich zaleceń naprawczych, propagacji pełnego błędu rekonstrukcji ani eksperymentu raw/corrected z równym pokryciem. Eksporter umożliwia podłączenie wyników wcześniejszego `poseproto`; nie potwierdza transferu syntetycznej kalibracji.

Dodanie ćwiczenia wymaga pakietu oraz nowych danych/uczenia, nie warunków po nazwie ćwiczenia. Test nazwy pakietu sprawdza interfejs; rozszerzalność na nowe rzeczywiste ćwiczenie pozostaje do zbadania. M1 i zakres pracy magisterskiej nie zostały automatycznie uznane za zamknięte lub zmienione.

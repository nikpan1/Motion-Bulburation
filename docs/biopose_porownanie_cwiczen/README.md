# Wzorzec → wykonanie → wyjaśnienie

Pięć nowych koncepcji prac magisterskich, **06–10**, przygotowanych 18.10.2026. Temat: biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka, rozwinięta w kierunku generycznego porównania ćwiczeń z demonstracją trenera.

Otwórz **[index.html](index.html)** lub [przewodnik](00_przewodnik/raport/raport.md). Pakiet działa niezależnie od pierwszej serii koncepcji.

| Kierunek | HTML | Markdown | Research | Demo |
|---|---|---|---|---|
| 06 PhaseLens | [raport](06_fazy_i_roznice/raport/raport.html) | [raport](06_fazy_i_roznice/raport/raport.md) | [historia](06_fazy_i_roznice/research/historia_analizy_i_researchu.md) | [instrukcja](06_fazy_i_roznice/demo/README.md) |
| 07 MotionPatch | [raport](07_minimalna_korekta/raport/raport.html) | [raport](07_minimalna_korekta/raport/raport.md) | [historia](07_minimalna_korekta/research/historia_analizy_i_researchu.md) | [instrukcja](07_minimalna_korekta/demo/README.md) |
| 08 EvidenceCoach | [raport](08_uzasadniony_feedback/raport/raport.html) | [raport](08_uzasadniony_feedback/raport/raport.md) | [historia](08_uzasadniony_feedback/research/historia_analizy_i_researchu.md) | [instrukcja](08_uzasadniony_feedback/demo/README.md) |
| 09 FairMotion Compare | [raport](09_roznica_czy_perspektywa/raport/raport.html) | [raport](09_roznica_czy_perspektywa/raport/raport.md) | [historia](09_roznica_czy_perspektywa/research/historia_analizy_i_researchu.md) | [instrukcja](09_roznica_czy_perspektywa/demo/README.md) |
| 10 IntentCoach | [raport](10_intencja_trenera/raport/raport.html) | [raport](10_intencja_trenera/raport/raport.md) | [historia](10_intencja_trenera/research/historia_analizy_i_researchu.md) | [instrukcja](10_intencja_trenera/demo/README.md) |

## Zawartość każdego folderu

- `raport/`: pełne, samodzielne warianty Markdown i HTML, zawierające wymagane osiem elementów, hipotezy, architekturę, eksperymenty, źródła i aplikację na końcu.
- `research/`: zapis działań i decyzji, wykonane zapytania, rejestr źródeł oraz macierz dowodów CSV.
- `demo/`: działający demonstrator, zależności, log i wyniki (JSON, NPZ, SVG, PNG).
- `wizualizacje/`: diagram projektowanej architektury SVG.

HTML ma nawigację, dwa motywy, styl druku i osadzone ilustracje. Do czytania nie wymaga internetu. Markdown zawiera wszystkie istotne ustalenia i liczby oraz odwołania do lokalnych ilustracji; przy przenoszeniu należy zachować foldery. Źródła zewnętrzne wymagają sieci.

## Status rezultatów

To koncepcje prac, nie ukończone badania na ludziach. Pięć demonstratorów zostało rzeczywiście uruchomionych, lecz wyłącznie na danych syntetycznych. Pełne pipeline'y RGB, trening reprezentacji na rzeczywistych danych i walidacja ekspertów są zadaniami przyszłych prac. Polecenia projektowanego API są wyraźnie oznaczone jako planowane.

Nie pobrano zbiorów wymagających kont lub zgód. Rejestr 21 źródeł dokumentuje zakres odczytu i ograniczenia; przegląd nie jest systematyczny ani wyczerpujący. Najbliższe prace trzeba uwzględnić przed ostateczną deklaracją nowości.

## Odtwarzanie

Instrukcja każdego demonstratora znajduje się w jego folderze. Narzędzia budowy raportów i kontroli pakietu opisano w [narzedzia/README.md](narzedzia/README.md). `manifest_sha256.txt` pozwala kontrolować integralność plików z archiwum.

---
title: "M4 — lokalne wyjaśnienia i kontrolowane przypadki błędów"
date: 2026-10-03
type: implementation-report
authors: ["Codex — implementacja i lokalna weryfikacja"]
sources:
  - ../masters-plan.md
  - ../abstract.md
  - M1-protocol.md
  - M2-M3-implementation.md
code: ../prototype/poseproto/evidence.py
experiment_code: ../prototype/experiments/stress.py
status: engineering-verified-synthetic-only
---

# Wynik etapu

Rozbudowano krok 11 M4: wyjaśnienie dotyczy teraz konkretnego stawu i ciągłego fragmentu sekwencji, ma jawny status wiarygodności i mierzalny wpływ więzu. Dodano osobny audyt pogorszeń względem referencji oraz pięć kontrolowanych scenariuszy syntetycznych. System nie zamienia wpływu korektora w poradę o poprawności ćwiczenia.

Nowe wyjaśnienia są automatycznie dostępne przy `poseproto run --explain` i w zamrożonych eksperymentach `experiments run`. Dla każdej sekwencji zapisują się `explanations.json`, czytelny `explanations.md` i `correction_reference_audit.json`. Raport zbiorczy zawiera odnośniki do tych plików. JSON zachowuje wszystkie fragmenty, Markdown pokazuje do 12 fragmentów na więz, uporządkowanych według wielkości wpływu; liczności dotyczą pełnego zapisu.

## Znaczenie statusów

Wszystkie wielkości przesunięcia są dzielone przez wspólną skalę podudzia z obserwacji. Dla każdego więzu porównywane są: pełny solver, wyłączenie więzu, połowa wagi oraz powtórzenie pełnego solvera z tą samą inicjalizacją.

| Status | Warunek i interpretacja |
|---|---|
| `supported` | Wszystkie przebiegi zaakceptowane; powtórzenie stabilne; wyłączenie i połowa wagi dają zmiany powyżej progu, o dodatnim iloczynie skalarnym kierunków. Potwierdza lokalną wrażliwość solvera. |
| `ambiguous` | Przebiegi dostępne, ale kontrole nie wystarczają: niestabilność, przeciwny kierunek, zbyt mała zmiana połowiczna lub nieoczekiwany wpływ wyłączonego więzu. |
| `unverifiable` | Brakuje danych albo przynajmniej jeden przebieg nie został zaakceptowany. Nie przypisujemy wpływu więzowi. |
| `no_effect` | Powtórzenie stabilne, obie interwencje poniżej progu. Nie oznacza to udowodnionego braku fizycznego znaczenia więzu. |

Miednica jest ustalona przez korektor i wyłączona z liczników wyjaśnień. Statusy są agregowane w ciągłe fragmenty bez łączenia przez przerwy. Zapis obejmuje indeksy klatek (koniec wyłączny), czas pierwszej i ostatniej próbki, klatkę szczytowego wpływu, wielkość wpływu i korekty oraz największy błąd powtórzenia w fragmencie. Pełny rekord sekwencji zachowuje wagi i diagnostykę solverów.

Próg `1e-5` długości podudzia jest jawnym **domyślnym progiem numerycznym do testów inżynierskich**. Nie został dobrany na rzeczywistym DEV, nie jest progiem klinicznym i nie domyka wymogu protokołu M1. Polityka jest zapisana w każdym rekordzie, a jej kod objęty hashem zamrożenia. Zgodność kierunków nie oznacza liniowości reakcji ani wyłącznej przyczynowości. Powtórzenie z tą samą inicjalizacją nie zastępuje testu wielu inicjalizacji.

## Eksperyment E-2026-10-03-02

Polecenie z katalogu `prototype`:

```powershell
..\.venv\Scripts\python.exe -m experiments stress --out outputs/my-m4-probes
```

Pięć wariantów jednej syntetycznej osoby, po 120 klatek; dwie inne osoby do kalibracji. Konfiguracja demonstracyjna jest ustalona przed wykonaniem prób i zapisana w `plan.json` wraz z hashami wejść, kodu oraz wersjami środowiska. Nie stroimy na tych przypadkach. Pięć wariantów nie stanowi pięciu niezależnych uczestników. Nie liczymy tu istotności ani populacyjnego bootstrapu.

[Raport przypadków](../prototype/outputs/m4-probes-verified/report.md) · [kontrole](../prototype/outputs/m4-probes-verified/controls.json) · [pełne wyniki](../prototype/outputs/m4-probes-verified/cases.json)

| Przypadek | Zmiana MAE kolana adaptive − raw [°] | Próbki pogorszone o >1° | Wyłączone próbki kolana |
|---|---:|---:|---:|
| Szum skorelowany z confidence | −1.42836 | 0 | 0 |
| Obserwacja równa referencji | +0.02730 | 0 | 0 |
| Kolano przesunięte o 0,12 m, confidence 0,99 | +0.01472 | 50 | 0 |
| Brak kolana przez 20 klatek | −0.99519 | 0 | 40 |
| Confidence przemieszane między klatkami | −1.08245 | 5 | 0 |

Zmiana błędu jest liczona na wspólnych, zaakceptowanych próbkach kątów. Próg 1° służy wyłącznie opisowi. Próbka oznacza jeden kąt jednego kolana; 20 odrzuconych klatek daje 40 wyłączonych próbek, ponieważ korektor konserwatywnie odrzuca całą klatkę. Liczności wyjaśnień mają inną jednostkę: staw × klatka dla 16 punktów, osobno dla każdego więzu.

**Kontrprzykład:** przy systematycznym błędzie z wysokim confidence występują zarówno `supported`, jak i `ambiguous`, a 50 próbek pogarsza się o ponad 1°. Poprawny opis działania solvera nie dowodzi poprawy rekonstrukcji. Średnia bliska zeru ukrywa poprawy i pogorszenia poszczególnych próbek. Czysty sygnał także zmienia się pod wpływem regularizacji.

**Kontrole:** przy zerowych wagach obydwu więzów każdy ma 1920 stawoklatek `no_effect` i zero `supported`. Przy wymuszonym limicie jednej iteracji każdy ma 1920 `unverifiable` i zero `supported`. Długa luka daje 320 `unverifiable` na każdy więz.

Audyt referencyjny jest osobną funkcją offline. Wnioskowanie i tworzenie wyjaśnień nie czytają referencji. Bez referencji audyt zapisuje `available=false`, a wyjaśnienia nadal opisują tylko interwencje algorytmiczne.

## Weryfikacja i stan planu

- Przeszło **46 testów**, w tym 7 nowych dla statusów, kierunków, niestabilności, rozdzielania fragmentów, serializacji JSON, niezależności od referencji i wykrywania pogorszeń.
- Ukończono pięć scenariuszy oraz dwie kontrole. Pierwsza próba `outputs/m4-probes` ujawniła błąd serializacji indeksu NumPy; naprawiono go i dodano sprawdzenie. Ten katalog jest nieukończony. Właściwy wynik to `outputs/m4-probes-verified`, zawierający `completion.json`.
- Ukończono również pełną ścieżkę DEV → kalibracja → zamrożenie → TEST z nowymi wyjaśnieniami: [research-m4](../prototype/outputs/research-m4/evaluation/report.md).
- Starsze zamrożenia pozostają historycznymi wynikami. Nowy kod celowo nie przechodzi ich kontroli hashy; dla nowej wersji należy wygenerować nowe zamrożenie. Nie nadpisano wcześniejszych wyników.

M4 jest rozwinięty implementacyjnie, lecz nie zamknięty badawczo. Nadal potrzebne są: rzeczywisty DEV i próg numeryczny ustalony na nim, test wielu inicjalizacji, baseline rankingu residuali, ocena wiarygodności i niepewności na danych rzeczywistych oraz referencyjne przypadki ruchu odbiegającego od wzorca. Brak dostępu do Fit3D pozostaje blokadą walidacji; wyniki syntetyczne nie uprawniają do twierdzeń o trafności porad ani jakości na ludziach.

---
title: "M2/M3 — audyt i powtarzalna ewaluacja prototypu"
date: 2026-10-03
type: implementation-report
authors: ["Codex — implementacja i weryfikacja w lokalnym projekcie"]
sources:
  - ../masters-plan.md
  - ../abstract.md
  - M1-protocol.md
  - M1-split-manifest.md
  - M1-summary.md
code: ../prototype/experiments/
status: engineering-verified-synthetic-only
---

# Wynik etapu

Dodano działającą warstwę eksperymentalną do istniejącego korektora `poseproto`. Umożliwia audyt danych, wybór parametrów wyłącznie na DEV, osobną kalibrację wag i przedziałów, zamrożenie konfiguracji oraz porównanie czterech metod na TEST. [Instrukcja i format manifestu](../prototype/experiments/README.md).

M1 nadal wymaga dostępu do Fit3D, oględzin próbki i potwierdzenia referencji. Ta implementacja przygotowuje M2/M3, ale nie zamyka ich kryteriów dotyczących reprezentatywnych rzeczywistych danych. Nie wdraża jeszcze pełnego front-endu AlphaPose → MotionBERT. Dostępny interfejs MediaPipe pozostaje demonstracją porównania dwóch filmów, a nie walidacją rekonstrukcji 3D.

## Zmiany i dowody

| Obszar | Implementacja / dowód | Ograniczenie |
|---|---|---|
| Dane i podziały | Manifest NPZ, identyfikatory, cztery rozłączne role, odrzucanie mieszania osób i ścieżek | Tożsamości muszą być poprawnie nadane przez autora danych |
| Audyt | Kontrola schematu, ważności referencji, skali, jednostek i osi deklarowanych w metadanych | Rzeczywista synchronizacja i poprawność mapowania wymagają przeglądu |
| DEV | 3 okna wygładzania, 4 konfiguracje korekty; wewnętrzne kalibracje z wyłączeniem ocenianej osoby | Mała siatka; brak twierdzenia o globalnie najlepszych parametrach |
| Zamrożenie | Hashe danych, kodu i manifestu, wersje bibliotek, seed, finalna kalibracja | Kontrola integralności, nie ochrona przed celowym strojeniem po TEST |
| Ewaluacja | Raw, smoothing, fixed, adaptive; CSV, wykresy, wyjaśnienia interwencyjne | W tym przebiegu tylko syntetyczne dane |
| Porównania | Różnice parowane, równy udział osób, bootstrap po osobach | Trzy osoby TEST nie pozwalają na mocne wnioskowanie populacyjne |
| Testy | 39 testów przeszło, w tym 9 nowych dla eksperymentów | Testy kodu nie zastępują walidacji metody na referencji |
| Odtworzenie | Dwa przebiegi: identyczne bajtowo `metrics.csv`, `summary.json`, `paired_participant_results.json` | Sprawdzono tę samą maszynę i środowisko |

Testy obejmują brak odczytu tablic CAL/TEST podczas strojenia, wykrycie zmiany referencji po zamrożeniu, wykrycie zmiany kodu i payloadu, brak referencji, zdegenerowane kąty oraz blokadę danych rzeczywistych bez zapisanego przeglądu. Istniejące testy obejmują m.in. znane kąty, metryki identycznych sekwencji, gradient, obsługę braków i niezależność korektora od referencji.

## Rejestr eksperymentu E-2026-10-03-01

- Cel: sprawdzenie pełnej ścieżki badawczej i jej odtwarzalności.
- Dane: generator `poseproto.synthetic.squat`, 9 syntetycznych osób, 18 sekwencji po 120 klatek. Podział 4/1/1/3 osoby DEV/CAL-W/CAL-O/TEST; po 2 sekwencje osoby.
- Konfiguracja wybrana przez DEV: `lambda_length=2`, `lambda_temporal=2e-5`, okno wygładzania `0.3 s`.
- Dobór korekty: wspólny cel fixed/adaptive; równe wagi metod i osób, MAE geometrycznego zgięcia kolana.
- [Manifest](../prototype/outputs/research-v1/dataset.json), [wybór DEV](../prototype/outputs/research-v1/selection.json), [zamrożenie](../prototype/outputs/research-v1/frozen.json).
- [Raport pierwszego przebiegu](../prototype/outputs/research-v1/evaluation/report.md), [raport powtórzenia](../prototype/outputs/research-v1/replay/report.md), [kontrola odtwarzalności](../prototype/outputs/research-v1/verification.json).

| Metoda | MAE kolana [°] | SN-MPJPE | Bezwzględny błąd ROM [°] |
|---|---:|---:|---:|
| raw | 1.80140 | 0.02286 | 3.98128 |
| smoothing | 0.98199 | 0.01328 | 1.61383 |
| fixed | 0.64845 | 0.00893 | 0.77935 |
| adaptive | 0.39334 | 0.00549 | 0.51827 |

W trzech sekwencjach TEST występuje po 9 klatek fallbacku adaptacyjnego, odpowiadających długiej luce obserwacji. Są zachowane w diagnostyce. SN-MPJPE jest bezwymiarową miarą po normalizacji podudziem; nie jest wynikiem w mm. Raw obejmuje wspólne przygotowanie i interpolację krótkich luk.

Wynik potwierdza działanie kodu w kontrolowanej symulacji. Generator ma znaną miednicę i szum powiązany z confidence, więc przewaga adaptive nie stanowi dowodu skuteczności na nagraniach ludzi ani poprawności feedbacku dotyczącego ćwiczenia. Pliki `outputs` są lokalne i ignorowane przez Git; polecenie `experiments demo` odtwarza komplet artefaktów.

## Decyzje i następny krok

1. Kolejny etap skoncentrowano na rdzeniu badawczym opisanym w `abstract.md`; rozszerzanie interfejsu wideo nie rozwiązałoby braku wiarygodnej ewaluacji.
2. Nie oznaczono M1/M2/M3 jako zakończonych. Implementacja i eksperyment syntetyczny są oddzielone od walidacji na rzeczywistych referencjach.
3. Kolejny krok zależny od danych: uzyskać dostęp do Fit3D, pobrać próbkę, potwierdzić mapowanie, jednostki, osie, synchronizację i jakość referencji; zapisać dowody w `Resources`.
4. Następnie podłączyć rzeczywiste wyjście wybranego estymatora do schematu NPZ, ustalić manifest osób przed ewaluacją i przeprowadzić ten sam proces audyt → DEV → kalibracja → TEST. Parametrów z demonstracji nie przenosić jako rzekomo zweryfikowanych na dane rzeczywiste.

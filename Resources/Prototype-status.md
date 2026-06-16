---
title: "Prototyp Python — stan implementacji"
date: "2026-10-03"
status: "działająca demonstracja syntetyczna; brak walidacji na danych rzeczywistych"
references:
  - "M1-protocol.md"
  - "M1-summary.md"
  - "../abstract.md"
code: "../prototype/poseproto/"
---

# Prototyp Python

Na prośbę użytkownika przygotowano [prototyp i instrukcję](../prototype/README.md) mimo braku dostępu do Fit3D. To eksperyment implementacyjny niezależny od formalnego zamknięcia etapów z `masters-plan.md`.

Zakres obejmuje sekwencje H36M17, cztery warianty (raw, filtr, korekta stała i adaptacyjna), kalibrację na rozłącznych osobach, empiryczne przedziały kątów, interwencje w solverze, metryki, wykresy i animację. Nie zawiera jeszcze front-endu RGB AlphaPose/MotionBERT.

[Raport sprawdzonego przebiegu](../prototype/outputs/demo-verified/results/report.md) powstał dla ziarna 20261003 i dwóch syntetycznych sekwencji testowych. Średni błąd kąta kolana: raw 2,020°, filtr 1,236°, fixed 0,682°, adaptive 0,417°. To jedynie test działania: generator celowo wiąże szum z confidence, więc wynik nie potwierdza hipotezy badawczej. Nie podaje się miar istotności ani uogólnienia na rzeczywistych ludzi.

Druga sekwencja ma kontrolowane braki. Dziewięć klatek długiej luki zostało oznaczonych jako fallback korektora; oś czasu została zachowana. Przeszło 11 testów jednostkowych, w tym numeryczna kontrola gradientu oraz brak korzystania z referencji przez korektor. Parametry demo nie były strojone na osobnym DEV.

Do kolejnego eksperymentu potrzebne są: dostęp i audyt rzeczywistych danych, jawna konwersja szkieletu oraz confidence, synchronizacja referencji, rozłączne podziały uczestników, strojenie na DEV i ponowna kalibracja. Aktualne ograniczenia i polecenia odtworzenia są w README. Status M1 pozostaje niezamknięty.

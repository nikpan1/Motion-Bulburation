---
title: "Interaktywny POC — integracja wyników M2–M4"
date: 2026-10-03
type: implementation-report
sources:
  - ../masters-plan.md
  - M2-M3-implementation.md
  - M4-implementation.md
code: ../prototype/video_poc/research.py
---

# Aktualizacja interfejsu

Zintegrowano istniejące wyniki M2–M4 z lokalnym POC pod adresem http://127.0.0.1:7860/. Dodano domyślną zakładkę Laboratorium M2–M4: wybór ukończonego przebiegu, metryki, szkielet klatka po klatce, wykresy z referencją i niepewnością, filtry lokalnych wyjaśnień oraz pobieranie artefaktów. Dotychczasową analizę filmów zachowano w zakładce Porównaj dwa filmy.

Przejrzano stan etapów: M2/M3 mają powtarzalną ścieżkę eksperymentalną; M4 ma wyjaśnienia i kontrprzykłady; M1 i walidacja na rzeczywistych danych pozostają otwarte. Priorytetem tej zmiany było udostępnienie już uzyskanych wyników, bez rozpoczynania kolejnego eksperymentu badawczego. Nie zmieniono kodu korektora ani zamrożeń eksperymentów.

## Co obejrzeć

1. `research-m4/evaluation` — najnowszy pełny przebieg sześciu sekwencji TEST z czterema metodami i nowymi wyjaśnieniami.
2. `m4-probes-verified` → `high_confidence_wrong_knee` — 50 próbek pogorszonych o ponad 1°, mimo wysokiego confidence. Filtr `ambiguous` pokazuje 190 fragmentów niejednoznacznego wpływu.
3. `m4-probes-verified` → `long_knee_occlusion` — wstrzymane wyjaśnienia dla luki obserwacji.
4. `research-v1/evaluation` — historyczny przebieg bez lokalnych rekordów M4; interfejs informuje o brakujących wyjaśnieniach.

Panel rozpoznaje zakończenie na podstawie znacznika `completion.json`, ale nie poświadcza ponownie integralności wszystkich plików ani zgodności historycznego kodu. Jest przeglądarką lokalnych wyników. Wyjaśnienia są przycinane w tabeli do 500 dopasowanych fragmentów, z jawnym licznikiem; pełny zapis pozostaje w artefaktach eksperymentu.

## Weryfikacja

Przeszło 49 testów, w tym nowe sprawdzenia pomijania nieukończonych przebiegów, odrzucania nieznanych ścieżek oraz filtrów i obsługi starszych wyników. Sprawdzono renderowanie wszystkich trzech ukończonych eksperymentów i zbudowanie aplikacji. W przeglądarce potwierdzono automatyczne wczytanie najnowszego wyniku, zmianę eksperymentu i sekwencji, licznik pogorszeń oraz filtr niejednoznacznych wyjaśnień.

[Instrukcja interfejsu](../prototype/video_poc/README.md). Dane syntetyczne i rzeczywiste nagrania pozostają wyraźnie opisane. Nie przeniesiono syntetycznej kalibracji do MediaPipe ani nie dodano niezweryfikowanej oceny poprawności ćwiczenia.

Sprawdzono również pełną analizę przykładowej pary filmów w przeglądarce: wynik 2,9° średniej różnicy kątowej, 84% pokrycia i wygenerowane wideo ze szkieletami. Test interfejsu wykrył brak aktualizacji szkieletu po wpisaniu numeru klatki klawiaturą; obsługę zmieniono na zdarzenie zmiany wartości, obejmujące również suwak.

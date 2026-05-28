---
title: "M1 — dziennik przeglądu i decyzji"
date: "2026-10-03"
status: "protokół roboczy do przeglądu"
---

# Dziennik badania

## Metoda wyszukiwania

Przegląd ukierunkowany na wykonalność pracy, nie systematyczny przegląd z deklaracją kompletności. Stan wyszukiwania: 2026-10-03. Uwzględniono fundamenty i wybrane publikacje/preprinty do tej daty.

Główne zapytania: „Fit3D dataset exercise videos ground truth license”, „biomechanical pose refinement uncertainty”, „MotionBERT github pretrained”, „SmoothNet temporal refinement”, „HuMoR robust pose estimation”, „OpenCapBench github”, „OpenCap Monocular”, „calibrated regression Kuleshov”, „Conformalized Quantile Regression”, „On the (In)fidelity and Sensitivity of Explanations”, „ManiPose”, „BioPose”, „biomechanical uncertainty pose refinement 2025 2026”.

Kryteria włączenia: źródło pierwotne, związek z co najmniej jednym wymaganiem M1, możliwość ustalenia sposobu pomiaru lub implementacji. Do macierzy włączono 19 kart źródeł. Oficjalne repozytoria służą weryfikacji implementacji, nie zastępują oceny wyników naukowych. Stan dostępu i głębokość analizy są w metadanych każdej karty. Publikacje opisane wyłącznie na poziomie abstraktu nie są przedstawiane jako szczegółowo odtworzone.

Wyłączono z dowodów: agregatory, posty Reddit, marketingowe obietnice, niepowiązane wyniki wyszukiwarki. Nie wykonywano zakupów publikacji. Prywatność szkieletu i Jev z abstract.md pozostają poza M1, ponieważ są opcjonalnymi rozszerzeniami.

## Ograniczenia dostępu i zakresu

- Fit3D Download: komunikat o wymaganym koncie; użytkownik potwierdził, że go nie ma.
- Fit3D Dataset Info i notebook: brak odczytanej próbki przez narzędzie WWW.
- SimTK OpenCap: HTTP 403; dokumentacja publikacji potwierdza deklarowaną dostępność, ale sesja nie potwierdziła pobrania.
- OpenCapBench CVF: HTTP 403; przeanalizowano pełny HTML preprintu oraz repozytorium, nie zakładano tożsamości wszystkich szczegółów wersji konferencyjnej.
- Savitzky–Golay: metadane oryginału i dokumentacja implementacji; bez zakupu pełnego tekstu.
- Repozytoria/wagi nie były instalowane ani uruchamiane. Link do modelu oznacza odnalezione miejsce dystrybucji, nie potwierdzony download i zgodność środowiska.
- Nie zweryfikowano wszystkich nowych prac ani pełnego łańcucha cytowań. Nowość pozostaje prowizoryczna.

## Rejestr decyzji

| ID | Decyzja robocza | Uzasadnienie / dowód | Konsekwencja i status |
|---|---|---|---|
| D01 | Rdzeń: jeden przysiad, offline, jedna nieruchoma kamera | abstract.md; L01/L02 | Zakres do potwierdzenia z promotorem |
| D02 | Fit3D TRAIN jako pierwszy kandydat | L02/L19, wspólna reprezentacja | Audyt próbki blokuje zatwierdzenie |
| D03 | OpenCap dla par naturalny/zmodyfikowany ruch | L09/L11 | Osobny audyt i mapowanie; opcjonalne STS |
| D04 | MotionBERT + AlphaPose jako zamrożony front-end | L03, kod H36M i demo | Uruchomienie, licencje wag i skala do sprawdzenia |
| D05 | Główne kąty geometryczne, nie pełna anatomia | L10/L16 | Ograniczenie twierdzeń biomechanicznych |
| D06 | Cztery warianty i wspólny input | masters-plan.md | Ablacja stałych/adaptacyjnych wag ma najwyższy priorytet |
| D07 | Osobna kalibracja wag i wyjścia | L12/L13 i zależność wyniku od wag | Mało osób → tylko empiryczna kalibracja pilotażowa |
| D08 | Wyjaśnienia z testami interwencji | abstract.md; L14 | Oddzielić opis solvera od poprawności ruchu |
| D09 | Bez tezy o pierwszeństwie połączenia biomechaniki i UQ | L08/L11/L17/L18 | Wkład musi wykazać eksperyment |
| D10 | Brak domyślnej redystrybucji źródłowych danych | Nieodczytane umowy danych | Do zamknięcia po uzyskaniu dostępu |
| D11 | M1 nie oznaczać jako w pełni zamkniętego | Nie ma próbki ani akceptacji promotora | Gotowy pakiet dokumentacyjny; otwarta bramka danych |

## Mapa twierdzeń do przyszłych dowodów

| Twierdzenie | Eksperyment w M3–M5 | Co wolno powiedzieć przed eksperymentem |
|---|---|---|
| Korekta zmniejsza błąd | E01: cztery warianty, identyczne wejścia i maski | Hipoteza |
| Adaptacja jest potrzebna | E02: stałe, surowe confidence, kalibrowane i permutowane wagi | Prowizoryczny wkład |
| Odchylenia są zachowane | E03: ROM/ekstrema/asymetria; później pary OpenCap | Bez etykiet tylko zachowanie cech ruchu |
| Niepewność pomaga | E04: pokrycie, szerokość, risk–coverage, failures | Nie confidence=probability |
| Wyjaśnienia są wierne | E05: interwencje i kontrole solvera | Weryfikacja zachowania algorytmu |
| Metoda jest odporna | E06: naturalne przypadki i osobno kontrolowane perturbacje | Brak generalizacji poza badane warunki |

Żaden E01–E06 nie został tutaj uruchomiony. To rejestr planowanych eksperymentów, nie wyników.

## Najbliższa czynność

Uzyskać dostęp do Fit3D i odczytać licencję; następnie wykonać audyt dwóch sekwencji development, zmaterializować manifest i przedstawić promotorowi protokół. Jeśli Fit3D pozostanie niedostępny, najpierw sprawdzić laboratoryjny OpenCap. Kontakt z autorami, zakładanie kont i akceptacja umów wymagają działania/zgody użytkownika; w tej sesji ich nie wykonywano.


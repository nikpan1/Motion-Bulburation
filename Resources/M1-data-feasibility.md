---
title: "M1 — wykonalność danych i audyt dostępu"
date: "2026-10-03"
status: "BLOCKED_SAMPLE_ACCESS"
---

# Dane i stan weryfikacji

**Stan faktyczny:** użytkownik potwierdził brak dostępu do Fit3D. Nie pobrano filmów, referencji ani wag. Nie sprawdzono żadnej zsynchronizowanej próbki RGB+MoCap. To otwarta bramka M1 z kroku 3, nie zadanie uznane za wykonane.

## Wybór i alternatywa

**Podstawowy kandydat: Fit3D, dostępna po uzyskaniu konta część TRAIN, przysiad.** Powód: dokumentowana kompatybilność z H36M ułatwia kontrolowaną ocenę małego modułu korekty. Podstawowy zakres RQ2 to zachowanie zmierzonej amplitudy, ekstremów i asymetrii, bez klasyfikowania ruchu jako błędnego.

**Alternatywa / dodatkowa walidacja: laboratoryjny OpenCap, przysiad i ewentualnie sit-to-stand.** Powód: opisane wykonania naturalne i celowo zmodyfikowane. Użycie wymaga sprawdzenia mapowania referencji markerowej na naszą reprezentację. OpenCap może zastąpić Fit3D dopiero po takim audycie; sama deklaracja dostępności nie zamyka bramki.

| Wymaganie | Fit3D — dowód i status | OpenCap — dowód i status |
|---|---|---|
| RGB + referencja ruchu | Dokumentacja [L02](Sources/02-fit3d-dataset.md) | Artykuł [L09](Sources/09-opencap-2023.md) |
| Szkielet | Deklarowane 25 punktów, w tym H36M17; indeksy pliku niezweryfikowane | Markery/IK; nie są gotowym H36M17 |
| Jednostki i osie | Niepotwierdzone na pliku; nie zgadujemy metrów/mm | Niepotwierdzone na pliku; sprawdzić nagłówki TRC/MOT i model |
| Kamery | Dokumentowane intrinsics/extrinsics, dwa modele dystorsji | Dokumentowane kalibrowane kamery; konkretne pliki nieodczytane |
| Czas | Dokumentowane 50 fps; parowanie klatek nieodczytane | Należy sprawdzić timestampy i resampling pomiarów |
| Braki referencji | Brak inspekcji masek i rekonstrukcji markerów | Brak inspekcji masek i jakości IK |
| Rzeczywiste zmiany ruchu | W artykule przykłady trainee/instructor; niepotwierdzone dostępne etykiety | L11 opisuje warianty naturalne i zmodyfikowane |
| Referencja testowa | Oficjalny TEST bez publicznego GT według [L19](Sources/19-imar-tools.md) | Dostęp i pełny zakres danych do sprawdzenia |
| Lokalna próbka | Brak; wymagane konto | Brak; strona SimTK zwróciła HTTP 403 |
| Licencja danych | Nie odczytano umowy konta | Nie odczytano licencji paczki |
| Werdykt | Kandydat dobrze dopasowany, dostęp niepotwierdzony | Kandydat dla RQ2, dostęp i mapowanie niepotwierdzone |

Referencje GHUM/SMPL-X oraz kąty wyznaczone przez IK mają błędy dopasowania/modelu. Nie nazywamy ich bezbłędnym pomiarem anatomii. Dla Fit3D trzeba ustalić pochodzenie konkretnych punktów joints3d, nie wnioskować o nim wyłącznie z hasła „ground truth” na stronie.

## Minimalny audyt próbki przed zamknięciem M1

Po uzyskaniu uprawnionego dostępu wybrać po jednej sekwencji przysiadu od dwóch osób z przyszłego development, obejmującej co najmniej jedno pełne powtórzenie; obejrzeć dostępne widoki tych samych sekwencji wyłącznie w audycie referencji. Nie wybierać osób testowych do debugowania. Dalszy algorytm dostaje jeden widok.

Zapisać rzeczywiste ścieżki, wersję wydania, SHA-256 każdego użytego pliku i tabelę:

| Kontrola | Warunek akceptacji |
|---|---|
| Tożsamość próby | Identyfikatory osoby, ruchu i kamery jednoznacznie łączą RGB, referencję i kalibrację |
| Szkielet | Nazwy i kolejność punktów odczytane ze źródła, odróżnione punkty wyliczane |
| Skala | Udokumentowana jednostka i konwersja; kontrola długości segmentów tylko pomocnicza |
| Transformacja | Znana konwencja R/t i dystorsji; projekcja stawów na RGB potwierdza osie i lewo/prawo |
| Synchronizacja | Timestampy/indeksy znane; minimum trzy zdarzenia ruchowe na osi czasu zgodne do jednej klatki RGB po transformacji czasu |
| Jakość referencji | Policzony udział braków/interpolacji; skoki i zamiany markerów zidentyfikowane |
| Pokrycie | Co najmniej 90% klatek powtórzenia z poprawną referencją wymaganych punktów; próg projektowy, nie standard kliniczny |
| Przydatność RQ2 | Referencja pokazuje mierzalny zakres ruchu; etykiety odchyleń istnieją tylko jeśli potwierdzono ich pochodzenie |
| Licencja | Zachowana treść warunków, data i dozwolone zastosowanie badawcze, przechowywanie i publikacja wyników |
| Split | Wystarczająco wielu różnych uczestników z wybranym ruchem i referencją |

Nie przesuwać przebiegów osobno dla każdej metody tak, aby dopasować je do GT. Próg jednej klatki jest kryterium technicznym projektu; jeśli jakość źródła go nie spełnia, raportować niepewność czasu i ograniczyć wnioski o ekstremach/prędkości.

## Dostęp, przechowywanie i redystrybucja

- [Fit3D Download](https://fit3d.imar.ro/download) wymaga konta; nie utworzono go i nie zaakceptowano umowy w imieniu użytkownika.
- [IMAR README](https://github.com/sminchisescu-research/imar_vision_datasets_tools) rozdziela licencje narzędzi i danych.
- [OpenCap Data Availability](https://doi.org/10.1371/journal.pcbi.1011462) wskazuje dostęp do danych i zgody na publikację wideo, ale pełne warunki paczki nadal wymagają odczytu.
- Do czasu odczytu warunków nie zatwierdzono redystrybucji danych. Plan przechowywania: lokalny katalog danych poza publikowanym repozytorium; w Resources jedynie notatki, identyfikatory, hashe i dozwolone zagregowane wyniki. Zrzuty RGB do pracy dopiero po sprawdzeniu warunków.
- Rdzeń nie wymaga nowych nagrań. Jeśli istniejące dane nie wystarczą, nowy zbiór wymaga osobnej decyzji oraz ustalenia zgód i procesu uczelni przed rekrutacją.

## Decyzja bramki

**Nie przechodzić do istotnej implementacji M2 na założeniu, że dane są już zweryfikowane.** Można przygotowywać schemat i czytać kod. Najpierw dostęp, audyt próbki i pełny manifest. Jeśli dostęp nie będzie możliwy, sprawdzić OpenCap albo uzgodnić z promotorem inny zbiór i zakres. Wizualna wiarygodność nie zastępuje referencji.


---
title: "M1 — podsumowanie analizy i protokołu"
date: "2026-10-03"
status: "część dokumentacyjna gotowa; M1 niezamknięte"
sources_reviewed: 19
---

# M1 — podsumowanie

Przygotowano ukierunkowany przegląd literatury i protokół do rozmowy z promotorem. **Nie można jeszcze potwierdzić pełnego zakończenia M1:** użytkownik nie ma dostępu do Fit3D, nie przeprowadzono audytu rzeczywistej próbki i nie uzyskano akceptacji promotora. Dokument nie zawiera wyników własnych eksperymentów.

## Rekomendacja

Zacząć od **przysiadu, jednej nieruchomej kamery RGB i analizy offline**, z zamrożonym front-endem AlphaPose → MotionBERT-Lite. Jako pierwszy zbiór sprawdzić **Fit3D TRAIN**; dostępna dokumentacja wskazuje wygodne powiązanie szkieletu z H36M17. Wykonać własny podział uczestników, ponieważ oficjalna referencja TEST nie jest udostępniona według repozytorium narzędzi. Źródła: [L02](Sources/02-fit3d-dataset.md), [L03](Sources/03-motionbert-2023.md), [L19](Sources/19-imar-tools.md).

Podstawowe pytanie brzmi: **czy ważenie obserwacji według skalibrowanego błędu poprawia rekonstrukcję względem tego samego modelu ze stałymi wagami, zachowując zmierzony ruch?** Cztery obowiązkowe warianty to raw, prosty filtr, korekta ze stałymi wagami i proponowana korekta adaptacyjna.

Jako dodatkowy lub alternatywny zbiór rozważyć **laboratoryjny OpenCap**, szczególnie dla par naturalny/zmodyfikowany przysiad i wstawanie z krzesła. Taki wybór wymaga osobnego mapowania referencji markerowej i sprawdzenia dostępu; strona SimTK zwróciła w tej sesji 403. Źródła: [L09](Sources/09-opencap-2023.md), [L11](Sources/11-opencap-monocular-2026.md).

## Najważniejsze wnioski

1. **Samo połączenie biomechaniki i niepewności nie stanowi nowości.** POT/UGRN już poprawia pozy na podstawie niepewności; Cotton–Sinz łączy posterior z biomechaniką, a OpenCap Monocular realizuje korektę pojedynczego wideo. Potencjalny wkład należy zawęzić do konkretnej metody kalibracji, kontroli zachowania ruchu i weryfikowalnych wyjaśnień. [L08](Sources/08-pot-ugrn-2023.md), [L17](Sources/17-biomechanics-confidence-2025.md), [L11](Sources/11-opencap-monocular-2026.md).
2. **Kąt trzech punktów nie jest pełnym kątem anatomicznym.** Zaczynamy od geometrycznego zgięcia kolana. Pełne rotacje stawów wymagają bogatszej reprezentacji i walidacji. [L10](Sources/10-opencapbench-2025.md).
3. **Skala demo estymatora nie jest potwierdzonym pomiarem metrycznym.** Protokół definiuje wynik pozy po jawnej normalizacji długością podudzia; wynik w mm jest warunkowy. [L03](Sources/03-motionbert-2023.md).
4. **Zachowanie ruchu można oceniać bez oceniania jego poprawności.** Mierzymy ROM, ekstrema, czas i asymetrię względem referencji. Twierdzenie o redukcji fałszywych porad wymaga osobnych adnotacji eksperta i pozostaje poza rdzeniem.
5. **Ranking ryzyka i kalibracja to dwa różne testy.** Raport obejmie pokrycie oraz szerokość przedziałów, a także risk–coverage. Mała liczba osób nie uzasadnia gwarancji conformal ani wnioskowania z milionów pozornie niezależnych klatek. [L12](Sources/12-calibrated-regression-2018.md), [L13](Sources/13-conformal-2019.md), [L18](Sources/18-landmark-uncertainty-2026.md).
6. **Wyjaśnienie wymaga interwencji w solverze.** Sam residual lub wartość loss nie dowodzi wpływu więzu. Zaplanowano usuwanie/osłabianie więzów, kontrole zbieżności i sprawdzenia niezależne od danych użytych do zbudowania opisu. [L14](Sources/14-explanation-infidelity-2019.md).

## Co zostało zapisane

| Plik / katalog | Zawartość |
|---|---|
| [M1-protocol.md](M1-protocol.md) | Zakres, pytania, front-end, reprezentacja, cztery warianty, metryki, niepewność, wyjaśnienia, analiza i zamrożenie |
| [M1-literature-matrix.md](M1-literature-matrix.md) | 19 źródeł, najbliżsi konkurenci, granice nowości i możliwe kontrargumenty |
| [Sources/](Sources/) | 19 osobnych kart publikacji/dokumentacji; metadane na górze, linki i stan dostępności kodu/wag |
| [M1-data-feasibility.md](M1-data-feasibility.md) | Kandydaci na dane, stan dostępu, audyt próbki i ograniczenia licencji |
| [M1-split-manifest.md](M1-split-manifest.md) | Deterministyczna reguła podziału osób; rzeczywiste ID jeszcze nieustalone |
| [M1-research-log.md](M1-research-log.md) | Wyszukiwanie, ograniczenia, decyzje, twierdzenia i plan dowodów |
| [masters-plan.md](../masters-plan.md) | Uaktualnione tylko potwierdzone pozycje M1 i link do niniejszego raportu |

## Co blokuje pełne zamknięcie

| Brak | Konkretny następny krok |
|---|---|
| Dostęp i warunki Fit3D | Uzyskać konto/dostęp, odczytać i zachować umowę danych |
| Empiryczna wykonalność | Zbadać dwie sekwencje przyszłego development: jednostki, kamera, czas, braki i jakość referencji |
| Rzeczywisty split | Uzupełnić ID/ścieżki/hashe; sprawdzić rozłączność osób i dostępność ćwiczenia |
| Ostateczna zgodność reprezentacji | Zatwierdzić mapowanie Fit3D–H36M oraz skalę na próbce |
| Uzgodnienia akademickie | Promotor: temat, zakres kąta geometrycznego, wkład i ograniczenia pilotażowej liczby osób |

Nie zakładano kont, nie wysyłano wiadomości ani danych, nie instalowano modeli. Brak dostępu został zapisany jako rzeczywiste ograniczenie, nie zastąpiony założeniem o pomyślnym audycie. W razie niedostępności Fit3D kolejna droga to weryfikacja laboratoryjnego OpenCap i rewizja protokołu przed implementacją.

Pracę wykonano na podstawie **AGENTS.md**, **abstract.md**, **masters-plan.md** i źródeł pierwotnych wskazanych w kartach. Przegląd jest ukierunkowany i nierównomierny pod względem głębokości; metadane kart rozróżniają pełny tekst, abstrakt i dokumentację. Nie jest dowodem kompletności literatury ani potwierdzeniem skuteczności metody.


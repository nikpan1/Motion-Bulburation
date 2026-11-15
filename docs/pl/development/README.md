# Proces tworzenia projektu

[English](../../en/development/README.md)

Aktualizuj obie wersje językowe przy każdej zmianie planu. Zachowuj te same identyfikatory etapów i kroków.

Plan prowadzi od opracowania podstaw badania w S1, przez minimalną implementację w S2 i wyznaczanie korekt z pomocą modelu w S3, do wyjaśnień dla użytkownika w S4 i opcjonalnych form wyniku w S5. Punktem wyjścia jest [koncepcja funkcjonalna](../concept.md). Dokumenty badawcze i specyfikacje znajdują się w `docs/`, a implementacja i generowane wyniki w miejscach wskazanych dla danego etapu.

## Tryb wykonania S2

14 listopada 2026 r. autor zlecił samodzielną, kolejną implementację S2 przez subagentów, ze sprawdzeniem lokalnym i osobnym commitem dla zadania. Podjęto uruchomienie AI-DLC, ale zainstalowane narzędzie odrzuca własne sugerowane polecenie `--propose poc`. Implementacja jest kontynuowana zgodnie z poleceniem wykonania zadań; nie oznacza to poprawnego uruchomienia procesu AI-DLC.

## Instrukcja AI-DLC dla agenta AI

1. Gdy użytkownik zleci wykonanie kroku z tego planu, samodzielnie uruchom skill `$aidlc`. Przekaż identyfikator kroku, oczekiwany wynik, kryterium ukończenia i powiązane dokumenty.
2. Przeprowadź proces w zleconym zakresie. W S2 stosuj [audyt samodzielności i zasady wykonania](autonomous-execution.md), aby rozstrzygać powierzone wybory techniczne bez ponownych pytań i zapisywać decyzje wykraczające poza ten zakres. Przed obietnicą pracy bez nadzoru sprawdź rzeczywiste ustawienia procesu; zachowaj obowiązkowe zatwierdzenia człowieka.
3. Korzystaj ze specyfikacji w `docs/en/` i aktualizuj odpowiadające dokumenty w `docs/pl/`, uwzględniając zmiany autora po polsku. Sprawdź wynik według kryterium ukończenia kroku i zapisz jego lokalizację oraz rezultat weryfikacji w polu „Dowód wykonania” lub w [szablonie etapu](stage-template.md).

## S1. Zdefiniowanie problemu i rozpoznanie rozwiązania

| Krok | Status | Zależność | Oczekiwany wynik | Kryterium ukończenia |
| --- | --- | --- | --- | --- |
| S1.1 | Done | Brak | [Problem badawczy](../problem.md) | Dokument wyjaśnia, kogo dotyczy problem, w jakiej sytuacji się pojawia i czego ta osoba potrzebuje się dowiedzieć z nagrania ćwiczenia. Określa cel oraz zapisuje założenia i otwarte pytania. |
| S1.2 | Done | S1.1 | [Wstępny abstrakt](../abstract.md) | Abstrakt zwięźle przedstawia problem, cel i oczekiwany wkład. Ewentualne podejście opisuje jako robocze i pozostawia otwarte decyzje zapisane w S1.1. |
| S1.3 | Done | S1.1, S1.2 | [Pipeline i architektura](../architecture.md) | Szkic pokazuje, jak system przechodzi od nagrań ćwiczeń do wskazówek, jakie elementy biorą w tym udział i jakie dane sobie przekazują. Wskazuje też, na którym etapie model biomechaniczny może wpłynąć na wynik. Wybór technologii pozostaje otwarty. |
| S1.4 | Done | S1.3 | [Przegląd literatury](../literature-review.md) i [bibliografia](../references.bib) | Przegląd odsyła do istotnych publikacji i dokumentacji systemów, porównuje ich podejścia do analizy ruchu i generowania wskazówek oraz wskazuje ustalenia i otwarte pytania, które mogą wpłynąć na szkic z S1.3. |

Do wstępnego abstraktu można wrócić w miarę postępów prac nad badaniem.

S1.3 i S1.4 ukończono jako wstępne analizy 14 listopada 2026 r. Dokumenty zawierają proponowany przepływ danych, odpowiedzialności komponentów, podsumowania źródeł i konsekwencje dla architektury. Zakres weryfikacji źródeł zapisano w przeglądzie. Wyniki stanowią materiał do kolejnej rozmowy o rozwiązaniu.

## S2. Minimalny proof of concept

Aktualny stan uruchomienia i ewentualne blokady wykonania zapisano w [notatce wykonania](execution-note.md).

Status etapu to `Partial`. Sekwencyjna implementacja i lokalna ocena objęły wszystkie 26 zadań. S2.1 do S2.25 mają status `Done`; S2.26 zachowuje częściową akceptację `Partial`, ponieważ podstawowe metryczne warianty modeli P2 nie mają niezależnej kalibracji fizycznej. [Pełna macierz](../variant-matrix.md) zawiera wszystkie 670 rezultatów podstawowych i 268 osobnych rezultatów diagnostyki znormalizowanej, w tym wyniki niedostępne i błędy. [Specyfikacja implementacyjna S2](s2-poc.md) zawiera dowody dla każdego zadania.

Lokalny eksperyment od nagrania do wskazówek porównuje analizę geometryczną, rekonstrukcję z gotowymi modelami OpenSim, walidację korekt i dwie metody dopasowania czasowego na pobranej próbce przysiadów. [Specyfikacja wariantów technicznych](../technical-variants.md) wskazuje komponenty i eksperymenty, a [wyniki](../poc-results.md) uzasadniają kontynuowanie prac w osobno określonym eksperymencie badawczym. Własny model ciała pozostaje późniejszą możliwością. Obecne dowody opisują zachowanie implementacji, nie poprawę jakości wskazówek.

## S3. Wyrównanie czasowe i wyznaczanie korekt z pomocą modelu

[Specyfikacja i dowody wykonania S3](s3-model-guided-feedback.md) dokumentują implementację analizy, kontrolowane porównanie na P4 i podgląd przestrzenny. S3 dopasowuje czas na podstawie obserwacji przed porównaniem interpretacji biomechanicznych i wyznaczeniem korekt z pomocą modelu.

| Zadania | Rezultat |
| --- | --- |
| S3.1–S3.6 | Osobny protokół, kontrakty etapów i sprawdzone dopasowanie DTW przed dalszym porównaniem. |
| S3.7–S3.11 | Parametry biomechaniczne mające podstawy do oceny, ich stabilność i przedziały dopasowanych odchyleń. |
| S3.12–S3.18 | Przeszukiwanie z pomocą modelu, kontrole przedziałów, ranking i dwujęzyczne wyjaśnienia powiązane z dowodami. |
| S3.19–S3.24 | Działający pipeline, interaktywny podgląd, kontrolowane porównania i lokalne wnioski. |
| S3.25–S3.29 | Animowany bryłowy model ciała, inspekcja przestrzenna, tryb prezentacji i sprawdzona lokalna demonstracja. |

S3 wykorzystuje istniejące komponenty P1/P2 i K1/K2. Polityka numeryczna porównania na P4 jest zamrożona w `configs/s3/evaluation.json`. Dla P2 dostępna jest diagnostyka znormalizowana, a skala fizyczna pozostaje niedostępna. P5 sprawdzono już w S2 i nie uwzględniono w kontrolowanej ocenie S3.

## S4. Wyjaśnienia zrozumiałe i użyteczne dla ćwiczących

[Wyniki S4](s4-results.md) opisują działający panel i przegląd jakościowy. Porównanie z uczestnikami i niezależna ocena wskazówek pozostają otwarte. S4 jest włączone w demonstracji i opcjonalne w zwykłych eksportach S3.

| Zadania | Rezultat |
| --- | --- |
| S4.1–S4.2 | Zamrożony wariant bazowy S3, przypadki do oceny, dwujęzyczny format komunikatów i zasady punktowania. |
| S4.3–S4.4 | Wyjaśnienia powiązane z danymi oraz integracja z Motion Lab. |
| S4.5–S4.6 | Pilotaż z użytkownikami, niezależna ocena wskazówek, wyniki i decyzja o wdrożeniu. |

## S5. Opisowy feedback i opcjonalna animacja ruchu

[Wyniki S5](s5-results.md) prowadzą do interaktywnej demonstracji z czterema parami nagrań i dziewięcioma warunkami analizy. Podgląd odtwarza zmianę z OpenSim. Konwersja przysiadu dla DNO nie przeszła kontroli, choć oficjalne demo DNO działa lokalnie.

[Stabilizacja pozy i wyrównanie faz](stabilized-phase-replay.md) opisują porównanie surowych i ustabilizowanych punktów, fazowe DTW oraz zsynchronizowane odtwarzanie.

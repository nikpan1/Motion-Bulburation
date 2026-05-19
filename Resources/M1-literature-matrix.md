---
title: "M1 — macierz literatury i granice nowości"
date: "2026-10-03"
status: "przegląd ukierunkowany; nie przegląd systematyczny"
---

# M1 — macierz literatury

Każdy identyfikator prowadzi do osobnej analizy z autorami, źródłami i dostępnością kodu/modeli. „Nie potwierdzono” opisuje zakres weryfikacji, a nie dowodzi braku danej cechy. Publikowane wyniki nie są naszymi eksperymentami. Brak wspólnego rankingu liczbowego jest zamierzony: wejścia, szkielety, alignment i zbiory nie są jednakowe.

## Metody najbliższe problemowi

| Praca | Wejście → wyjście | Więzy / regularizacja | Niepewność | Dane i miary analizowane w źródle | Kod / modele | Ograniczenie istotne dla M1 |
|---|---|---|---|---|---|---|
| [L01 AIFit](Sources/01-aifit-2021.md) | Wideo → poza, powtórzenia, feedback | Cechy ćwiczenia i porównanie z instruktorem | Czułość coacha nie jest kalibracją | Fit3D; rekonstrukcja i zgodność feedbacku z wersją na referencji | Narzędzia danych tak; pełne wagi niepotwierdzone | Feedback referencyjny również generuje algorytm |
| [L03 MotionBERT](Sources/03-motionbert-2023.md) | Sekwencje 2D → 3D H36M | Wyuczona reprezentacja czasowo-przestrzenna | Confidence detektora nie oznacza błędu 3D | H36M; MPJPE; inne zadania w publikacji | Oficjalny kod i linki do wag | Skala demo wymaga jawnej obsługi |
| [L04 SmoothNet](Sources/04-smoothnet-2022.md) | Sekwencja pozy → poprawiona sekwencja | Wyuczony model czasowy | Kalibracji nie potwierdzono | M.in. H36M/3DPW; MPJPE, PA-MPJPE, acceleration | Kod i pretrained models | Płynność i trafność są różnymi celami |
| [L06 HuMoR](Sources/06-humor-2021.md) | 2D/3D/RGB(-D) → ruch i kształt | Prior przejść, kontakt i optymalizacja | Rozkład ruchu; nie to samo co kalibracja błędu | AMASS dla prioru; różne modalności; szczegółowych tabel metryk nie wyekstrahowano | Kod i instrukcje modeli | Silny prior, zależności modelu ciała i starsze środowisko |
| [L07 PhysCap](Sources/07-physcap-2020.md) | Pojedyncze RGB → ruch globalny | IK, fizyka, kontakt, grawitacja | Kalibracji nie potwierdzono | Benchmarki pozy i wiarygodności fizycznej; pełnej listy nie zweryfikowano | Repozytorium demo | Szerszy model niż nasz minimalny szkielet |
| [L08 POT/UGRN](Sources/08-pot-ugrn-2023.md) | Poza 2D → poprawiona 3D | Topologia szkieletu, attention | Uczona niepewność kieruje refinementem | H36M: MPJPE; 3DHP: PCK/AUC | Oficjalnych zasobów nie potwierdzono | Już realizuje uncertainty-guided refinement |
| [L09 OpenCap](Sources/09-opencap-2023.md) | Wiele kamer → kinematyka/dynamika | Augmentacja markerów, IK, symulacja | Nie cel tej analizy | Laboratoryjne MoCap/siły; błędy kinematyki i dynamiki | Kod; dane przez SimTK | Różne wejście kamerowe; referencja IK modelowa |
| [L10 OpenCapBench](Sources/10-opencapbench-2025.md) | Punkty z 2 kamer → kąty OpenSim | Triangulacja i IK | Kalibracji nie potwierdzono | OpenCap; RMSE przebiegów kątów | Kod i SynthPose | Nie jest bazowym protokołem monocular |
| [L11 OpenCap Monocular](Sources/11-opencap-monocular-2026.md) | 1 RGB → WHAM → refinement → IK | Reprojekcja, stopy, temporalność | Confidence weighting; nie utożsamiać z kalibracją | OpenCap, squat/STS/walking; MAE kinematyki | Kod, zależności i licencje opisane | Preprint; wymaga m.in. znanego wzrostu |
| [L15 ManiPose](Sources/15-manipose-2024.md) | 2D → wiele hipotez 3D | Ograniczenie do rozmaitości pozy | Ocena wiarygodności hipotez | Metryki pozy i spójności; pełnych tabel nie analizowano | Nie potwierdzono | Wiarygodna geometria nie usuwa niejednoznaczności głębi |
| [L16 BioPose](Sources/16-biopose-2025.md) | Monocular RGB → mesh → biomechaniczna poza | NeurIK i refinement 2D | Kalibracji nie potwierdzono | Benchmarki rekonstrukcji; szczegółowe wyniki poza wyekstrahowanym zakresem | Strona projektu; kod/wagi niepotwierdzone | Inna definicja stawów i modelu |
| [L17 Cotton–Sinz](Sources/17-biomechanics-confidence-2025.md) | Multiview keypoints → posterior trajektorii | Różniczkowalna biomechanika i likelihood | Posterior, korelacje, przedziały i ECE | Testy syntetyczne i multiview; ECE na detekcjach 2D | Nie potwierdzono | Brak referencji pozy do bezpośredniej kalibracji 3D |
| [L18 Pace i in.](Sources/18-landmark-uncertainty-2026.md) | Punkty 3D → landmarki | Temporalna sieć i funkcje strat | Heteroscedastyczność, MC dropout | AMASS; MPJPE, Spearman, risk–coverage, ROC/PR-AUC | Nie potwierdzono | Ranking zamiast bezwzględnej kalibracji; bez testu pełnego RGB pipeline |

## Źródła danych i metod oceny

| Źródło | Wkład do protokołu | Metryka / kontrola | Zasoby i ograniczenia |
|---|---|---|---|
| [L02 Fit3D](Sources/02-fit3d-dataset.md) | RGB, kamery, referencja 3D, powtórzenia | Pozycje i kąty geometryczne | Dostęp przez konto; audyt próbki niewykonany |
| [L19 IMAR Tools](Sources/19-imar-tools.md) | Format i obsługa challenge | Mapowanie i walidacja formatu | TEST bez udostępnionej referencji; licencja kodu ≠ danych |
| [L05 Savitzky–Golay/SciPy](Sources/05-savitzky-golay.md) | Prosty baseline wygładzania | Amplituda, ekstrema i błąd po filtracji | Implementacja bez trenowania; strojenie na development |
| [L12 Kuleshov i in.](Sources/12-calibrated-regression-2018.md) | Kalibracja regresji | Pokrycie versus poziom nominalny, szerokość | Abstrakt/strona publikacji; nie daje gotowego modelu błędu pozy |
| [L13 Romano i in.](Sources/13-conformal-2019.md) | Rozdział uczenia i kalibracji; wymienialność | Marginalne pokrycie przedziałów | Kod CQR; mało osób i zależność klatek ograniczają gwarancje |
| [L14 Yeh i in.](Sources/14-explanation-infidelity-2019.md) | Wyjaśnienia sprawdzane perturbacją | Zgodność ze zmianą wyjścia, stabilność | Kod dla saliency; nasza adaptacja jest własną metodą |

## Roboczy wkład i możliwość jego obalenia

Nie bronimy twierdzeń, że jako pierwsi:
- stosujemy biomechanikę w estymacji z jednej kamery — L07, L11, L16;
- korygujemy pozy według niepewności — L08;
- łączymy biomechanikę, confidence i przedziały — L17;
- zachowujemy nietypowe ruchy — motywacja L17 i przypadki L11;
- odrzucamy niepewne pomiary — L18;
- generujemy interpretowalny feedback do ćwiczeń — L01.

**Hipoteza wkładu:** mały, reprodukowalny moduł korekty zamrożonego estymatora, którego wagi obserwacji są empirycznie dopasowane do błędów, a wpływ więzów jest sprawdzany interwencjami; ocena jednocześnie obejmuje niezależną referencję, zachowanie mierzalnych cech wykonanego ruchu i jakość niepewności po korekcie.

Jest to hipoteza o wartości metody i protokołu, nie potwierdzona deklaracja pierwszeństwa. Najbliższe porównania koncepcyjne: **L17, L11, L08, L18 i L16**.

| Twierdzenie robocze | Co je wesprze | Co je osłabi lub obali |
|---|---|---|
| Adaptacyjne wagi wnoszą wartość | Poprawa względem identycznego modelu ze stałymi wagami; kontrola wyłączająca kalibrację | Taki sam wynik po stałych/permutowanych wagach; efekt wyłącznie wygładzania |
| Korekta zachowuje ruch | Błędy ROM, ekstremów i trajektorii nie rosną; potwierdzenie wobec MoCap | Wygładzenie usuwa rzeczywiste ekstrema lub asymetrię |
| Niepewność nadaje się do kontroli jakości | Pokrycie i szerokość oraz mniejszy błąd przy takim samym retention | Sama korelacja bez kalibracji; odrzucanie większości trudnych osób |
| Wyjaśnienia odzwierciedlają algorytm | Przewidywany wpływ potwierdzają niezależne interwencje i kontrola solvera | Rankingi wartości loss nie przewidują zmiany; wynik zależy od inicjalizacji |
| Podejście ma odrębny wkład | Różnica wobec powyższych prac potwierdzona implementacją i eksperymentem | Istniejąca metoda realizuje i ocenia ten sam zestaw elementów; brak nowej wiedzy |

Wnioski o przewadze ograniczamy do odtworzonych wariantów, danych i metryk. Do twierdzenia o przewadze nad literaturą potrzeba dodatkowo uruchomić co najmniej najbliższy wykonalny konkurencyjny system w porównywalnych warunkach.


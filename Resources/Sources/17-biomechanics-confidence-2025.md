---
id: "L17"
title: "Biomechanical Reconstruction with Confidence Intervals from Multiview Markerless Motion Capture"
authors: ["R. James Cotton","Fabian Sinz"]
publication: "2025; arXiv:2502.06486v1, preprint"
source_url: "https://arxiv.org/html/2502.06486v1"
code_repository: null
model_or_weights: "Nie potwierdzono dedykowanego repozytorium tej wersji pracy."
accessed: "2026-10-03"
review_scope: "Pełny HTML: sekcje 2.1, 2.2, 3 i 4"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L17 — Biomechanical Reconstruction with Confidence Intervals from Multiview Markerless Motion Capture

## Ustalenia ze źródła

Autorzy dopasowują wariacyjny posterior trajektorii przez różniczkowalny model biomechaniczny i wiele kamer. Obejmują zależności między kątami oraz likelihood zależny od confidence. Celowo unikają prioru typowych pozycji, aby nie uprzedzać wyniku wobec nietypowego ruchu. Sekcja 2.2 mówi, że ECE liczony jest względem detekcji 2D, ponieważ nie ma referencji pozy; wybrane detekcje pełnią rolę pseudo-ground-truth.

## Ocena i zastosowanie w pracy — wnioski własne

Najmocniejszy kontrargument wobec nowości „biomechanika + niepewność + zachowanie nietypowego ruchu”. Naszą potencjalną różnicą jest jeden widok, audytowalne interwencje i ocena względem niezależnego toru MoCap. Kalibracja na reprojekcji nie dowodzi kalibracji kątów 3D. To ograniczenie wprost wynika z opisanego sposobu walidacji.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/html/2502.06486v1)
- [Źródło 2](https://arxiv.org/abs/2502.06486)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


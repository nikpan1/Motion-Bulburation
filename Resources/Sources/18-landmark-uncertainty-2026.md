---
id: "L18"
title: "Uncertainty-Aware Mapping from 3D Keypoints to Anatomical Landmarks for Markerless Biomechanics"
authors: ["Cesare Davide Pace","Alessandro Marco De Nunzio","Claudio De Stefano","Francesco Fontanella","Mario Molinara"]
publication: "2026; arXiv:2603.26844v1, status recenzji niepotwierdzony"
source_url: "https://arxiv.org/html/2603.26844v1"
code_repository: null
model_or_weights: "Nie potwierdzono oficjalnego kodu ani checkpointu."
accessed: "2026-10-03"
review_scope: "Pełny HTML: sekcje 2.3–3.5, 4"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L18 — Uncertainty-Aware Mapping from 3D Keypoints to Anatomical Landmarks for Markerless Biomechanics

## Ustalenia ze źródła

Temporalne mapowanie 20 punktów na 43 landmarki korzysta z heteroscedastyczności i MC dropout. Eksperymenty na AMASS oceniają korelację błędu z niepewnością, risk–coverage i detekcję outlierów. Sekcja 3.5 jawnie koncentruje się na rankingu, nie bezwzględnej kalibracji. Opis markerów zawiera również padding.

## Ocena i zastosowanie w pracy — wnioski własne

Bezpośrednio odbiera nowość samemu selektywnemu odrzucaniu niepewnych klatek w biomechanice. Wynik z AMASS nie potwierdza działania na rzeczywistym monocular RGB. Do krytycznej weryfikacji: opis MC dropout mówi o włączeniu tylko w ewaluacji; reprodukcja powinna wyjaśnić zgodność z treningiem. Nie przyjmujemy paddingu jako prawdziwej referencji markerowej.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/html/2603.26844v1)
- [Źródło 2](https://arxiv.org/abs/2603.26844)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


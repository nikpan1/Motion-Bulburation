---
id: "L16"
title: "BioPose: Biomechanically-accurate 3D Pose Estimation from Monocular Videos"
authors: ["Farnoosh Koleini","Muhammad Usama Saleem","Pu Wang","Hongfei Xue","Ahmed Helmy","Abbey Fenwick"]
publication: "2025; WACV; analizowana wersja arXiv v1"
source_url: "https://arxiv.org/html/2501.07800v1"
code_repository: null
model_or_weights: "Strona autorów dostępna; nie potwierdzono kompletnego kodu i wag."
accessed: "2026-10-03"
review_scope: "HTML artykułu, abstrakt i strona autorów"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L16 — BioPose: Biomechanically-accurate 3D Pose Estimation from Monocular Videos

## Ustalenia ze źródła

BioPose łączy MQ-HMR, sieć NeurIK i refinement kierowany obserwacjami 2D. Wierzchołki mesh są markerami wirtualnymi dla rekonstrukcji biomechanicznej. Refiner optymalizuje reprezentację podczas inferencji.

## Ocena i zastosowanie w pracy — wnioski własne

Kolejny bezpośredni poprzednik monocular biomechanical refinement. Różnica naszego projektu ma dotyczyć małego, jawnego modelu korekty oraz testów kalibracji i atrybucji, nie ogólnej idei połączenia wizji z IK. Niezgodność definicji stawów może dominować nad poprawą postprocessingu. Nie przepisujemy wyników do wspólnego rankingu bez identycznych danych i reprezentacji.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/html/2501.07800v1)
- [Źródło 2](https://m-usamasaleem.github.io/publication/BioPose/BioPose.html)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


---
id: "L10"
title: "OpenCapBench: A Benchmark to Bridge Pose Estimation and Biomechanics"
authors: ["Yoni Gozlan","Antoine Falisse","Scott Uhlrich","Anthony Gatti","Michael Black","Akshay Chaudhari"]
publication: "2024 preprint; WACV 2025"
source_url: "https://arxiv.org/html/2406.09788v1"
code_repository: "https://github.com/StanfordMIMI/OpenCapBench"
model_or_weights: "SynthPose: odnośniki do modeli Hugging Face w README."
accessed: "2026-10-03"
review_scope: "Pełny HTML preprintu: sekcje 3–5; repozytorium. Wersja CVF niedostępna (403)."
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L10 — OpenCapBench: A Benchmark to Bridge Pose Estimation and Biomechanics

## Ustalenia ze źródła

Benchmark przelicza predykcje na kinematykę OpenSim i ocenia RMSE kątów. Opisana konfiguracja używa dwóch kamer i triangulacji. Referencje kątów pochodzą z markerowego MoCap oraz IK, zatem także zależą od modelu. Autorzy wskazują ograniczenia rzadkich zestawów centrów stawów i proponują gęstsze punkty SynthPose.

## Ocena i zastosowanie w pracy — wnioski własne

Nie wolno utożsamiać kąta trzech punktów H36M z pełnym anatomicznym kątem OpenSim. Nasz rdzeń mierzy geometrię szkieletu; pełna biomechanika wymaga dodatkowych markerów i zweryfikowanego mapowania. Wyniki dwóch kamer są kontekstem, nie bezpośrednim baseline dla jednego widoku.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/html/2406.09788v1)
- [Źródło 2](https://github.com/StanfordMIMI/OpenCapBench)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


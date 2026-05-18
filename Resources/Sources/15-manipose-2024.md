---
id: "L15"
title: "ManiPose: Manifold-Constrained Multi-Hypothesis 3D Human Pose Estimation"
authors: ["Cédric Rommel","Victor Letzelter","Nermin Samet","Renaud Marlet","Matthieu Cord","Patrick Pérez","Eduardo Valle"]
publication: "2024; NeurIPS; preprint 2023"
source_url: "https://papers.nips.cc/paper_files/paper/2024/hash/c223aaf2c89379cbde179858d3af1b0d-Abstract-Conference.html"
code_repository: null
model_or_weights: "Nie potwierdzono oficjalnego repozytorium/wag w tej sesji."
accessed: "2026-10-03"
review_scope: "Abstrakt publikacji i pierwsza część PDF"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L15 — ManiPose: Manifold-Constrained Multi-Hypothesis 3D Human Pose Estimation

## Ustalenia ze źródła

ManiPose produkuje wiele hipotez 3D z oceną ich wiarygodności i ogranicza wyniki do rozmaitości pozy. Autorzy argumentują, że same MPJPE, P-MPJPE i PCK nie opisują wystarczająco spójności szkieletu.

## Ocena i zastosowanie w pracy — wnioski własne

Silny punkt odniesienia dla niejednoznaczności głębi oraz zachowania długości kości. Nasza pojedyncza skorygowana poza nie rozwiązuje wielomodalnej niepewności. Trzeba raportować przypadki pozornie poprawnej geometrii z błędnym kierunkiem ruchu i nie utożsamiać wiarygodności hipotezy z empirycznie skalibrowanym błędem.

## Pochodzenie informacji

- [Źródło 1](https://papers.nips.cc/paper_files/paper/2024/hash/c223aaf2c89379cbde179858d3af1b0d-Abstract-Conference.html)
- [Źródło 2](https://arxiv.org/abs/2312.06386)
- [Źródło 3](https://openreview.net/pdf?id=xxY8d4rnSb)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


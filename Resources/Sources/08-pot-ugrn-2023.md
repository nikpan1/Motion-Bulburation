---
id: "L08"
title: "Pose-Oriented Transformer with Uncertainty-Guided Refinement for 2D-to-3D Human Pose Estimation"
authors: ["Han Li","Bowen Shi","Wenrui Dai","Hongwei Zheng","Botao Wang","Yu Sun","Min Guo","Chenglin Li","Junni Zou","Hongkai Xiong"]
publication: "2023; AAAI 37(1), 1296–1304"
source_url: "https://ojs.aaai.org/index.php/AAAI/article/view/25213"
code_repository: null
model_or_weights: "Nie potwierdzono oficjalnego repozytorium ani checkpointu w sprawdzonych źródłach."
accessed: "2026-10-03"
review_scope: "PDF: Method, Experiments, tabele ablacji"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L08 — Pose-Oriented Transformer with Uncertainty-Guided Refinement for 2D-to-3D Human Pose Estimation

## Ustalenia ze źródła

POT uwzględnia topologię szkieletu, a UGRN wykorzystuje niepewność punktów do refinementu. Losowanie wokół predykcji zachodzi w treningu; inference korzysta z przewidywanej pozy bez tego losowania. Ocena obejmuje Human3.6M (MPJPE po wyrównaniu miednicy) i MPI-INF-3DHP (PCK/AUC).

## Ocena i zastosowanie w pracy — wnioski własne

Bezpośredni kontrargument wobec hasła „pierwsza korekta z niepewnością”. Kandydat pracy różni się jawną funkcją celu, kalibracją po zamrożeniu estymatora i testami wpływu więzów. Wyników przy różnych wejściach 2D nie porównujemy w jednej tabeli rankingowej. Skalibrowanie przedziałów nie wynika z poprawy MPJPE.

## Pochodzenie informacji

- [Źródło 1](https://ojs.aaai.org/index.php/AAAI/article/view/25213)
- [Źródło 2](https://arxiv.org/pdf/2302.07408)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


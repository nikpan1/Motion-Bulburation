---
id: "L13"
title: "Conformalized Quantile Regression"
authors: ["Yaniv Romano","Evan Patterson","Emmanuel J. Candès"]
publication: "2019; NeurIPS"
source_url: "https://arxiv.org/abs/1905.03222"
code_repository: "https://github.com/yromano/cqr"
model_or_weights: "Kod eksperymentów; brak modelu pozy."
accessed: "2026-10-03"
review_scope: "Abstrakt, artykuł i README projektu"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L13 — Conformalized Quantile Regression

## Ustalenia ze źródła

Metoda łączy regresję kwantylową z kalibracją conformal, tworząc adaptacyjne przedziały. Gwarancja marginalnego pokrycia wymaga odpowiednich założeń wymienialności; nie zapewnia automatycznie pokrycia każdego stawu czy każdej osoby.

## Ocena i zastosowanie w pracy — wnioski własne

W M1 nie obiecujemy gwarantowanych przedziałów conformal: liczba niezależnych osób kalibracyjnych jest zbyt mała, a sąsiednie klatki zależne. Dla n niezależnych wyników próg split conformal ma rangę ceil((n+1)*(1-alpha)); jeśli przekracza n, skończony kwantyl empiryczny nie daje nominalnej gwarancji. To ważniejsze niż pozorna duża liczba klatek. Podstawą będą empiryczne wykresy kalibracji i jawne ograniczenia.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/abs/1905.03222)
- [Źródło 2](https://papers.nips.cc/paper/8613-conformalized-quantile-regression.pdf)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


---
id: "L04"
title: "SmoothNet: A Plug-and-Play Network for Refining Human Poses in Videos"
authors: ["Ailing Zeng","Lei Yang","Xuan Ju","Jiefeng Li","Jianyi Wang","Qiang Xu"]
publication: "2022; ECCV"
source_url: "https://arxiv.org/abs/2112.13715"
code_repository: "https://github.com/cure-lab/SmoothNet"
model_or_weights: "Pretrained models i warianty okien w oficjalnym README."
accessed: "2026-10-03"
review_scope: "Abstrakt i oficjalne README"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L04 — SmoothNet: A Plug-and-Play Network for Refining Human Poses in Videos

## Ustalenia ze źródła

Sieć poprawia sekwencje pozy przez modelowanie zależności czasowych osobno dla punktów. Autorzy oceniają jakość rekonstrukcji i przyspieszenia; repozytorium zawiera modele i obsługę różnych estymatorów oraz zbiorów, m.in. Human3.6M i 3DPW. Nie jest to prosty filtr liniowy ani jawny model biomechaniczny.

## Ocena i zastosowanie w pracy — wnioski własne

Istotny konkurent dla tezy o skuteczności postprocessingu. W rdzeniu M1 pozostaje prosty filtr, a SmoothNet jest dodatkowym porównaniem, jeśli zasoby pozwolą. Bez jego eksperymentalnego odtworzenia wnioski ograniczamy do czterech własnych wariantów; nie deklarujemy przewagi nad współczesnymi metodami wygładzania.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/abs/2112.13715)
- [Źródło 2](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136650615.pdf)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


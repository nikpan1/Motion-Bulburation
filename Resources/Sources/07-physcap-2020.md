---
id: "L07"
title: "PhysCap: Physically Plausible Monocular 3D Motion Capture in Real Time"
authors: ["Soshi Shimada","Vladislav Golyanik","Weipeng Xu","Christian Theobalt"]
publication: "2020; ACM TOG / SIGGRAPH Asia"
source_url: "https://vcai.mpi-inf.mpg.de/projects/PhysCap/"
code_repository: "https://github.com/soshishimada/PhysCap_demo_release/"
model_or_weights: "Dostępne repozytorium demonstracyjne; kompletność wag niezweryfikowana."
accessed: "2026-10-03"
review_scope: "Strona autorów i repozytorium demo"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L07 — PhysCap: Physically Plausible Monocular 3D Motion Capture in Real Time

## Ustalenia ze źródła

PhysCap łączy estymację punktów, inverse kinematics i optymalizację fizyczną. Uwzględnia kontakt z podłożem, grawitację, kolizje i stabilność ruchu; autorzy wprowadzają także miary fizycznej wiarygodności.

## Ocena i zastosowanie w pracy — wnioski własne

Wyklucza nowość samego dodania fizyki do monocular pose. Nasz minimalny szkielet bez palców stóp i pewnej płaszczyzny podłoża nie uzasadnia pełnych więzów kontaktu ani wniosków o równowadze. Pozostawiamy je poza rdzeniem. Brak potwierdzonego w analizowanej stronie protokołu kalibracji i wyjaśnień nie jest dowodem ich nieistnienia w całej literaturze.

## Pochodzenie informacji

- [Źródło 1](https://vcai.mpi-inf.mpg.de/projects/PhysCap/)
- [Źródło 2](https://vcai.mpi-inf.mpg.de/projects/PhysCap/data/physcap.pdf)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


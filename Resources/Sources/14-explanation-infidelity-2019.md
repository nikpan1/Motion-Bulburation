---
id: "L14"
title: "On the (In)fidelity and Sensitivity of Explanations"
authors: ["Chih-Kuan Yeh","Cheng-Yu Hsieh","Arun Sai Suggala","David I. Inouye","Pradeep Ravikumar"]
publication: "2019; NeurIPS"
source_url: "https://papers.nips.cc/paper_files/paper/2019/hash/a7471fdc77b3435276507cc8f2dc2569-Abstract.html"
code_repository: "https://github.com/chihkuanyeh/saliency_evaluation"
model_or_weights: "Nie dotyczy — narzędzia oceny wyjaśnień."
accessed: "2026-10-03"
review_scope: "Abstrakt, wprowadzenie PDF, strona autora i repozytorium"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L14 — On the (In)fidelity and Sensitivity of Explanations

## Ustalenia ze źródła

Praca rozdziela zgodność wyjaśnień ze zmianą modelu pod perturbacją oraz wrażliwość wyjaśnień. Minimalna wrażliwość sama nie wystarcza: stałe, nieinformatywne wyjaśnienie także jest stabilne. Autorzy analizują wyjaśnienia cech modeli, nie więzy optymalizacji ruchu.

## Ocena i zastosowanie w pracy — wnioski własne

Inspiracja metodologiczna, nie gotowy dowód naszego algorytmu. W pracy sprawdzimy zapowiedzianą zmianę po usunięciu lub osłabieniu więzu. Nie nazwiemy własnej miary bezpośrednim odtworzeniem infidelity Yeh. Wartość składnika celu nie stanowi atrybucji; ponowna optymalizacja musi mieć kontrolowaną inicjalizację i status zbieżności.

## Pochodzenie informacji

- [Źródło 1](https://papers.nips.cc/paper_files/paper/2019/hash/a7471fdc77b3435276507cc8f2dc2569-Abstract.html)
- [Źródło 2](https://www.davidinouye.com/publication/yeh-2019-infidelity/)
- [Źródło 3](https://openreview.net/pdf/9decc9ad840fdb251a7a3d46ca0892dfcecd0958.pdf)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


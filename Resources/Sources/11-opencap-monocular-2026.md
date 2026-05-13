---
id: "L11"
title: "OpenCap Monocular: 3D Human Kinematics and Musculoskeletal Dynamics from a Single Smartphone Video"
authors: ["Selim Gilon","Emily Y. Miller","Scott D. Uhlrich"]
publication: "2026; arXiv:2603.24733v1, preprint"
source_url: "https://arxiv.org/html/2603.24733v1"
code_repository: "https://github.com/utahmobl/opencap-monocular"
model_or_weights: "WHAM/ViTPose i modele OpenSim/SMPL jako zależności; patrz README."
accessed: "2026-10-03"
review_scope: "Pełny HTML: sekcje 2.2–2.5; README i licencja deklarowana w nim"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L11 — OpenCap Monocular: 3D Human Kinematics and Musculoskeletal Dynamics from a Single Smartphone Video

## Ustalenia ze źródła

System optymalizuje wynik WHAM z ważoną confidence reprojekcją, więzami stóp i wygładzaniem, potem wykonuje IK. Zakłada nieruchomą kamerę i znany wzrost. Walidacja obejmuje naturalne oraz zmodyfikowane przysiady i wstawanie z krzesła u 10 osób; używa widoku przednio-bocznego 45°. Średni raportowany MAE rotacji 4,8° dotyczy konkretnego zestawu stopni swobody, nie naszego kąta kolana. Kod deklaruje PolyForm Noncommercial i zależności z odrębnymi licencjami.

## Ocena i zastosowanie w pracy — wnioski własne

Najbliższy konkurent całego pipeline. Sama optymalizacja, confidence weighting oraz zachowanie zmienionego ruchu nie są wystarczającym wyróżnikiem. Potrzebujemy dowodu wartości kalibracji i weryfikowalnych wyjaśnień. Odtworzenie jest rozszerzeniem porównania; podstawowe cztery warianty pozostają na jednym estymatorze.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/html/2603.24733v1)
- [Źródło 2](https://raw.githubusercontent.com/utahmobl/opencap-monocular/main/README.md)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


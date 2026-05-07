---
id: "L03"
title: "MotionBERT: A Unified Perspective on Learning Human Motion Representations"
authors: ["Wentao Zhu","Xiaoxuan Ma","Zhaoyang Liu","Libin Liu","Wayne Wu","Yizhou Wang"]
publication: "2023; ICCV"
source_url: "https://arxiv.org/abs/2210.06551"
code_repository: "https://github.com/Walter0807/MotionBERT"
model_or_weights: "https://huggingface.co/walterzhu/MotionBERT ; konkretny checkpoint demo w docs/inference.md"
accessed: "2026-10-03"
review_scope: "Abstrakt; README; docs/inference.md; dataset_wild.py; infer_wild.py; LICENSE"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L03 — MotionBERT: A Unified Perspective on Learning Human Motion Representations

## Ustalenia ze źródła

Model wykorzystuje reprezentację ruchu i lifting sekwencji punktów 2D. Repozytorium określa 17 punktów H36M i ścieżkę RGB przez AlphaPose FastPose/Halpe. Kod demo normalizuje współrzędne, a opcja pixel zmienia skalę wyjścia; nie jest dowodem metrycznych metrów. Dostępny kod ma Apache-2.0, AlphaPose deklaruje użycie niekomercyjne. Detektor i wagi należy rozpatrywać oddzielnie.

## Ocena i zastosowanie w pracy — wnioski własne

Wybrany warunkowo: zgodny szkielet i dostępny pipeline, bez trenowania nowego estymatora. Confidence 2D jest cechą wejściową, nie wariancją błędu 3D. Ocena podstawowa powinna używać kątów i jawnej normalizacji skali. Stan uruchomienia: nie uruchamiano; potrzebny test checkpointu, środowiska i numeracji klatek.

## Pochodzenie informacji

- [Źródło 1](https://arxiv.org/abs/2210.06551)
- [Źródło 2](https://raw.githubusercontent.com/Walter0807/MotionBERT/main/docs/inference.md)
- [Źródło 3](https://raw.githubusercontent.com/Walter0807/MotionBERT/main/lib/data/dataset_wild.py)
- [Źródło 4](https://raw.githubusercontent.com/Walter0807/MotionBERT/main/infer_wild.py)
- [Źródło 5](https://raw.githubusercontent.com/Walter0807/MotionBERT/main/LICENSE)
- [Źródło 6](https://github.com/MVIG-SJTU/AlphaPose)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


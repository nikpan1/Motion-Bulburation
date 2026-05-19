---
id: "L19"
title: "IMAR Vision Datasets Tools — format danych i ograniczenia ewaluacji"
authors: ["sminchisescu-research / zespół IMAR"]
publication: "Dokumentacja repozytorium; odczyt 2026"
source_url: "https://raw.githubusercontent.com/sminchisescu-research/imar_vision_datasets_tools/main/README.md"
code_repository: "https://github.com/sminchisescu-research/imar_vision_datasets_tools"
model_or_weights: "Opcjonalne GHUM i SMPL-X; osobne procedury dostępu."
accessed: "2026-10-03"
review_scope: "README: License, struktura, Datasets download, Notebooks"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L19 — IMAR Vision Datasets Tools — format danych i ograniczenia ewaluacji

## Ustalenia ze źródła

README opisuje train/test, info.json i template.json oraz notebooki wizualizacji i ewaluacji. Wyraźnie informuje, że referencji oficjalnego testu nie udostępniono, więc przykładowa ewaluacja nie uruchomi się bez nich. Licencja narzędzi nie jest licencją zbioru.

## Ocena i zastosowanie w pracy — wnioski własne

Kluczowa konsekwencja M1: lokalna ocena kalibracji, kątów i wyjaśnień wymaga wewnętrznego podziału TRAIN według osób. Nie nazywamy go oficjalnym benchmarkiem Fit3D. Nie wpisujemy fikcyjnych ID uczestników do manifestu. Próba otwarcia notebooka i Dataset Info nie dostarczyła próbki; audyt formatu pozostaje dokumentacyjny.

## Pochodzenie informacji

- [Źródło 1](https://raw.githubusercontent.com/sminchisescu-research/imar_vision_datasets_tools/main/README.md)
- [Źródło 2](https://fit3d.imar.ro/code)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


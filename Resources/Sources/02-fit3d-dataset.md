---
id: "L02"
title: "Fit3D Dataset — dokumentacja zbioru i dostęp"
authors: ["Zespół Fit3D / IMAR","autorzy AIFit"]
publication: "Dokumentacja WWW; odczyt 2026"
source_url: "https://fit3d.imar.ro/fit3d"
code_repository: "https://github.com/sminchisescu-research/imar_vision_datasets_tools"
model_or_weights: "GHUM i SMPL-X wskazane na stronie; modele wymagają odrębnego dostępu."
accessed: "2026-10-03"
review_scope: "Strony: Fit3D, Download, Challenges"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L02 — Fit3D Dataset — dokumentacja zbioru i dostęp

## Ustalenia ze źródła

Dokumentacja opisuje 8 osób w TRAIN i 3 w TEST, cztery widoki, RGB 900×900 przy 50 fps, parametry kamer oraz szkielet 25 punktów zawierający 17 punktów Human3.6M. Modele powierzchni powstają przez dopasowanie do markerów, obrazów i skanów. Oficjalny test ma pojedynczy widok. Pobieranie wymaga ważnego konta. Strona challenge wymienia MPJPE, MPJPE-PA i błąd translacji miednicy.

## Ocena i zastosowanie w pracy — wnioski własne

Pierwszy wybór do oceny pozy i kątów geometrycznych przysiadu. Stan: potwierdzona dokumentacja, nie próbka danych. Jednostki, synchronizacja, definicje punktów oraz warunki wykorzystania wymagają audytu plików i licencji. Dopasowany mesh jest referencją modelową, nie niezależnym pomiarem anatomii. Nie zakładamy dostępności etykiet poprawności ćwiczenia.

## Pochodzenie informacji

- [Źródło 1](https://fit3d.imar.ro/fit3d)
- [Źródło 2](https://fit3d.imar.ro/download)
- [Źródło 3](https://fit3d.imar.ro/challenges)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


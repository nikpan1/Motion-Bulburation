---
id: "L05"
title: "Smoothing and Differentiation of Data by Simplified Least Squares Procedures; scipy.signal.savgol_filter"
authors: ["Abraham Savitzky","Marcel J. E. Golay","dokumentacja implementacji: zespół SciPy"]
publication: "1964; Analytical Chemistry 36(8), 1627–1639; bieżąca dokumentacja SciPy"
source_url: "https://pubs.acs.org/doi/full/10.1021/ac60214a047"
code_repository: "https://github.com/scipy/scipy"
model_or_weights: "Nie dotyczy — filtr bez wyuczonych wag."
accessed: "2026-10-03"
review_scope: "Metadane oryginału; dokumentacja API, bez dostępu do pełnego oryginału"
status: "analiza źródła; bez reprodukcji eksperymentów"
---

# L05 — Smoothing and Differentiation of Data by Simplified Least Squares Procedures; scipy.signal.savgol_filter

## Ustalenia ze źródła

Filtr Savitzky’ego–Golaya wykorzystuje lokalne dopasowanie wielomianu. Dokumentacja SciPy określa window_length, polyorder, deriv, delta oraz sposób obsługi brzegów, w tym mode=interp. Rząd wielomianu musi być mniejszy od długości okna.

## Ocena i zastosowanie w pracy — wnioski własne

Reprodukowalny baseline dla przetwarzania offline. W protokole porównujemy kilka okien wyrażonych w sekundach, wybierając je wyłącznie na development. Wygładzenie może zmienić amplitudę i ekstrema — ocena błędu względem referencji jest konieczna. Brak uczenia nie zwalnia z kontroli strojenia.

## Pochodzenie informacji

- [Źródło 1](https://pubs.acs.org/doi/full/10.1021/ac60214a047)
- [Źródło 2](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_filter.html)

Powiązania: [macierz literatury](../M1-literature-matrix.md), [protokół](../M1-protocol.md).


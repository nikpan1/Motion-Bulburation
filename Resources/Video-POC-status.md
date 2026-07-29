---
title: "POC wideo — interfejs dwóch nagrań i feedback porównawczy"
date: "2026-10-03"
status: "działający interfejs lokalny; brak walidacji oceny techniki na realnych ćwiczeniach"
code: "../prototype/video_poc/"
references: ["Feedback-concept.md", "Feedback-implementation.md", "M1-protocol.md", "Sources/22-mediapipe-video.md", "Sources/23-gradio-video.md"]
---

# Wynik

Dodano [lokalną aplikację Python/Gradio](../prototype/video_poc/README.md): dwa wejścia wideo, wybór przedziałów czasu, MediaPipe33, pomiary geometryczne, DTW lub czas względny, opis różnic, film ze szkieletami, wykresy i ZIP danych. Instalacja znajduje się w osobnym `.venv-video`. Wagi Full pobrano z oficjalnego źródła Google. Nie zmieniono modelu badawczego ani metryk M1.

## Zakres feedbacku

Wynik opisuje różnice względem wybranego filmu, wraz z pomiarami i fragmentami czasu. Nie zawiera reguł poprawności specyficznych dla ćwiczeń. Nie przypisuje oceny 0–100 ani nie stwierdza błędnej techniki bez eksperckiego standardu. Uczony model syntetyczny z `assessment` pozostaje oddzielny: jego kalibracja i reprezentacja nie zostały potwierdzone na MediaPipe i realnych filmach.

Rozbudowa spełnia przepływ film → punkty → porównanie → feedback opisowy. Normatywny feedback pozostaje zależny od adnotacji ekspertów i walidacji; nie został zastąpiony automatycznie podobieństwem do pojedynczego wzorca.

## Sprawdzenie

Przeszło 30 testów. Integracja wykryła osobę na klipie z powtórzonego oficjalnego zdjęcia testowego MediaPipe; identyczne wejścia dały 0° różnicy. Brak osoby skutkuje odmową porównania. W interfejsie sprawdzono wgrywanie obu filmów, analizę, wyświetlenie feedbacku i odtwarzanie wyniku. Klip statyczny jest testem technicznym, nie badaniem ruchu; właściwe nagrania użytkownika pozostają do oceny.

Nowe rezultaty trafiają do `prototype/outputs/video`, a cache wejść do `prototype/.gradio-cache`. Program działa lokalnie na `127.0.0.1`; nie publikuje filmów ani raportów. Instrukcja zawiera wymagania nagrania, zachowanie danych i ograniczenia interpretacji.

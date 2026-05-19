---
title: "Gradio — Video and Blocks"
authors: ["Gradio maintainers"]
url: "https://www.gradio.app/docs/gradio/video"
blocks: "https://www.gradio.app/docs/gradio/blocks"
code: "https://github.com/gradio-app/gradio"
model: null
accessed: "2026-10-03"
review_scope: "wyniki oficjalnej dokumentacji; sygnatury i kod lokalnie zainstalowanego Gradio 6.29.1"
---

# Zastosowanie w POC

Gradio udostępnia pola wideo i obsługę funkcji Python w interfejsie przeglądarkowym. W POC wykorzystano dwa wejścia, parametry fragmentów, kolejkę analizy i prezentację wyników.

Lokalny kod komponentu wskazał, że `include_audio=False` uruchamia konwersję przez program ffmpeg w PATH. Zmieniono wejścia tak, aby zachować oryginalne audio, a wynikowy film jest niezależnie kodowany do H.264 przez ffmpeg dostarczony w imageio-ffmpeg. Wynik nie zawiera dźwięku. Jest to opis sprawdzonej integracji, nie ogólna gwarancja obsługi wszystkich kodeków.

Serwer POC działa na adresie loopback, bez funkcji publicznego udostępniania. Dane pozostają w lokalnych katalogach wyników i cache. To decyzje konfiguracji projektu.

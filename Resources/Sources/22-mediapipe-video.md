---
title: "Pose landmark detection — Python and model guide"
authors: ["Google AI Edge / MediaPipe team"]
url: "https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python"
model_documentation: "https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker"
code: "https://github.com/google-ai-edge/mediapipe"
model: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
accessed: "2026-10-03"
review_scope: "oficjalna dokumentacja API, numeracja punktów i odnośnik do modelu"
---

# Zastosowanie w POC

Dokumentacja opisuje tryb VIDEO, timestampy i wyjścia w układzie obrazu oraz world. Model wyznacza 33 punkty, umożliwiając bezpośrednie obliczanie kątów kończyn. Wersję Full wykorzystano jako lokalny front-end CPU.

Decyzja projektowa: zachować MediaPipe33 w nowym torze wideo; nie przedstawiać go jako zweryfikowanego adaptera H36M17. Visibility/presence nie są skalibrowaną pewnością feedbacku. Dokumentacja nie potwierdza dokładności oceny techniki ćwiczeń naszego systemu.

Wagi i biblioteka zostały uruchomione. Test integracyjny używał [oficjalnego obrazu testowego](https://storage.googleapis.com/mediapipe-assets/pose.jpg), powielonego w klipie. Potwierdza działanie detekcji i obsługi wideo, nie rekonstrukcji ruchu. Model zapisuje źródło i lokalny SHA256 w `prototype/models`.

# PhaseLens — nagranie demonstracyjne

[Odtwórz MP4](phaselens-demo.mp4) · [sprawdź pochodzenie i SHA-256](phaselens-demo.provenance.json) · [abstrakt i opis pipeline'u](../abstrakt-rozwiazania.md)

32-sekundowy, niemy film 960×540 pokazuje: wejście dwóch nagrań i etapy pipeline'u, animowane pięć abstrakcyjnych kanałów sygnału syntetycznego, faktycznie wywołaną ścieżkę DTW, wyniki macierzy baseline'ów oraz trzy przebiegi modelu uczonego i wynik interwencji. Wszystkie plansze są podpisane jako demonstracja syntetyczna. Nie ma w nim klatek osób, anatomicznego szkieletu ani zweryfikowanej porady dla pacjenta.

Nagranie wygenerowano skryptem [`scripts/render_phaselens_video.py`](../../../scripts/render_phaselens_video.py) z generatora `local_deviation`, algorytmu `align_dtw` i zapisanych przebiegów P4. Plik JSON obok filmu podaje hash MP4, parametry kodowania, hashe kart modeli, wag, podsumowania interwencji i samego skryptu. Domyślne uruchomienie po odtworzeniu artefaktów `.artifacts/phaselens/learning/p4-final-seed-*` i `p4-final-interventions/`:

```bash
.venv/bin/python scripts/render_phaselens_video.py
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height -of default=noprint_wrappers=1 docs/phaselens/visualization/phaselens-demo.mp4
```

Pełna komenda do odtworzenia trzech przebiegów uczenia i interwencji na świeżych ścieżkach znajduje się w [abstrakcie](../abstrakt-rozwiazania.md). Uczenie na danych rzeczywistych i dopuszczenie feedbacku pozostają otwarte według [bramki P4-12](../evidence/P4-12-learned-feedback-gate.md).

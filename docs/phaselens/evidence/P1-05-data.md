# P1-05 — Engineering RGB pair evidence

Date: 2026-10-18 UTC. Source commit: [`rohanx01/Squat-Analysis-Model@49db5ea`](https://github.com/rohanx01/Squat-Analysis-Model/tree/49db5ea81034f22b9d46df6123098e0e80b81c34). The source README's project-wide MIT declaration and the limits on media-specific provenance are recorded in the [data-access audit](../data-access-audit.md).

Acquisition: `git clone --depth 1 https://github.com/rohanx01/Squat-Analysis-Model.git /tmp/phaselens-rohan`, followed by copying the two `Results/*.mp4` files to the ignored `.artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/` directory. `git rev-parse HEAD` returned `49db5ea81034f22b9d46df6123098e0e80b81c34`.

Actual `sha256sum` output:

```text
6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f  correct_results.mp4
8888f825ddd06254a9e091a2c1c6441bfac3a01d62204761d67245c23814840d  incorrect_results.mp4
```

`ffprobe` reported H.264, 526×956, 30/1 fps, 1022 frames, 34.066667 s, 30,240,343 bytes for the first file, and H.264, 506×968, 30/1 fps, 594 frames, 19.8 s, 16,412,585 bytes for the second. `ffmpeg -hide_banner -loglevel error -ss 2 -i FILE -frames:v 1 -f null -` exited 0 for each file. Frames at 2 s and contact sheets were visually inspected: a real person, bodyweight squat motion, analyzer overlays and GUI chrome are present.

Actual byte audit from the repository root:

```text
PYTHONPATH=src python -c 'from phaselens.data_audit import audit_media; print(audit_media("configs/data/development.yaml"))'
{'ok': True, 'issues': [], 'checked': 2}
```

The pair meets the **engineering video acquisition/open/hash** aspect of P1-05. It is not expert-validated; the upstream `correct`/`incorrect` filenames are not adopted as ground-truth form labels. The repository license statement does not separately prove video authorship or subject consent, so usage is limited to internal, noncommercial smoke testing and media remains out of Git. Revalidate rights or replace footage before training, redistribution, publication of frames, or a production demonstration.

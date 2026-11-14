# Repetition video reader

[Polski](../pl/video-reader.md)

`src/motion_bulbulation/video_reader.py` verifies the frozen manifest hash and selected video checksum, seeks to the requested start and checks decoder positions throughout the inclusive interval. It rejects missing or changed videos, invalid bounds and unexpected decoding failures. Excluded and held-out cases require explicit diagnostic or final-evaluation overrides.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-5 inspect-repetition --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

The real run read exactly 80 frames, indices 201 through 280, with timestamps `index / 30` seconds. Two reads produced identical indices. Exported `first.jpg` and `last.jpg` were visually inspected: both show the expected person and camera; `repetition.json` preserves the index/time mapping and source provenance. This verifies the declared experimental video convention, not unresolved motion-capture synchronization.

Adapters can call `load_manifest(path)`, `get_case(manifest, case_id)`, then `iter_repetition(dataset_root, case)`. Each `VideoFrame` contains `index`, `timestamp_s` and the decoded `bgr` array. The iterator avoids retaining the full repetition; `read_repetition` materializes a list when needed. Callers selecting cases must use `get_case` to apply exclusion and held-out checks.

All 24 tests pass, including inclusive boundaries, a single final frame, timestamp preservation, identical repeated decoding, modified manifests, changed/truncated/missing videos and explicit case overrides.

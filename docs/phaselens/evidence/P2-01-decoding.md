# P2-01 — Source-time video decoding

Executed 2026-10-18T19:17:48Z with FFmpeg/FFprobe 7.1.5 and Python 3.12.
`phaselens.ingestion` probes presentation timestamps, encoded dimensions,
orthogonal rotation metadata, codec, duration and SHA-256. It samples the
**first real source frame at or after** each crop-relative `1/sample_fps`
grid point, without duplicating indices. Source frame index and the original
presentation timestamp are retained for every decoded RGB frame. The crop
uses `[start_s, end_s)` on the original source timeline; no time is shifted
to zero. FFmpeg's display autorotation is retained and its RGB byte count is
checked against the display dimensions.

Verification from repository root:

```bash
.venv/bin/python -m pytest tests/ingestion -q
```

Initial result: **4 passed in 1.32 s**. The generated variable-frame-rate fixture
has source PTS `0.0, 0.1, 0.4, 0.9 s`; a crop `[0.35, 0.85)` samples the
frame at original PTS `0.4 s` and index 2. A 64×48 encoded clip carrying a
90° display rotation decodes as 48×64 RGB. Empty/corrupt files and invalid
intervals raise `VideoDecodeError`. A real engineering reference video was
also probed: H.264, 526×956, 1022 source frames, 34.066667 s, PTS starts at
0.0 s; decoding a `[2, 3)` crop at 2 fps produced frames at 2.0 and 2.5 s,
each 1,508,568 RGB bytes.

The first full 103-sample reference run exposed a decoder failure missed by
the two-frame test: an FFmpeg `select` expression containing every sampled
index failed with `Cannot allocate memory` and produced no pose. P2-01 was
reopened. The decoder now streams raw RGB frames in source order, keeps only
the chosen frames, and checks every frame's byte count. Memory no longer grows
with the length of a filter expression or the number of selected indices.
A new 12-second, 120-sample fixture passes. Rerunning
`.venv/bin/python -m pytest tests/ingestion -q` gave **5 passed**, and the
34.066667-second real reference decoded all 103 selected frames from source
PTS 0.0 through 34.0 s in the first successful full run
`.artifacts/phaselens/runs/p2-reference-full-v2/`. This failure and fix are
retained in the execution log; the failing bundle has only a diagnostic.

**Limits:** This stage supports only nonnegative, strictly increasing source
PTS and 0/90/180/270° display rotation. Corrupt timestamps and arbitrary
display transforms fail explicitly. It does not estimate repetition bounds;
the caller must supply a crop or accept the whole video.

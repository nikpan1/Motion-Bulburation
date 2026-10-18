# P1-07 — Controlled fixture evidence

**Observed on:** 2026-10-18, Python 3.12.14.  
**Source:** `src/phaselens/fixtures.py`, `configs/fixtures/manifest.json`, and `tests/fixtures/test_fixtures.py`.  
**Data type:** generated abstract 2D signals only. No RGB video, human annotations, biomechanics, or clinical labels were used.

The suite has eight named cases: global speed, start offset, local deviation, shortened hold, omitted phase, reordered movements, occlusion, and repeated ambiguous pose. The manifest records each transformation, its regional and time labels, expected correspondence type, observational class, interpretation, and realism limit. The generator records original seconds, per-channel visibility, the expected phase map where identifiable, and a separate construction-provenance map. Omitted reference phase has no execution match; repeated identical cycles have construction provenance but no uniquely observable local-phase target. Global speed is labelled task dependent, not assumed harmless.

Replay from the repository root:

```bash
PYTHONPATH=src python -m phaselens.fixtures --out .artifacts/fixtures --seed 20261018
PYTHONPATH=src python -m unittest discover -s tests/fixtures -v
python -m compileall -q src/phaselens/fixtures.py tests/fixtures/test_fixtures.py
```

The generation command wrote one manifest and eight case JSON files to ignored `.artifacts/fixtures/`. Inspection found 101 reference frames and 101 execution frames in every case, with execution durations from 2.8 to 4.6 s. The test command completed **12 tests, 0 failures** in 0.053 s. The compile command exited 0. A byte comparison between the generated and tracked manifest exited 0; both had SHA-256 `e524a2944e1509e96b1b008c799a6ea828cd5ca2aa95ab508beb6b29d0b5c169` at this revision. The generated local-deviation JSON had SHA-256 `197e5b0331d97cbaa763da607d66596a31d7874da2c1779e45730e60420f854a`. A second write with identical parameters produced identical bytes in the automated test.

The checks cover case coverage, deterministic seeds, timestamp monotonicity, visibility/null consistency, global timing, unmatched prefix, local spatial deviation, shortened hold duration, omitted-phase gap, nonmonotone reordered mapping, occlusion, repeated-pose ambiguity, and serialized output consistency. For the detailed generation formulas and interpretation boundaries, see [fixture specification](../fixtures.md). The earlier [synthetic DTW demo](../../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md) is retained as a regression reference; its existing numbers are not evaluated as results on this suite.

**Limit:** Synthetic construction verifies data plumbing and controlled correspondence cases only. It cannot support claims about RGB pose accuracy, real exercise quality, injury risk, or expert agreement. Later observation/evaluation work should map real `PoseSequence` outputs to a comparable event format without treating these abstract channels as anatomical joints.

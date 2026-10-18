# P2-08 — Declared invariant matrix

Executed with `.venv/bin/python -m pytest tests/observations -q`:
**13 passed**. Numerical assertions use `pytest.approx` floating-point
tolerance; the strict joint-position transformation is mathematical rather
than a quality-score threshold.

| Transformation | Expected for this representation | Verification |
| --- | --- | --- |
| Resize the same display image | Unit-interval x/y unchanged | Map pixel coordinates at 100×100 and 200×150; named positions agree. |
| Common image translation and 0.7 scale, without clipping | Optional root-relative positions unchanged | Clip median torso scale becomes 0.7×; every transformed point agrees and projects back. Primary image coordinates deliberately change. |
| Explicit horizontal reflection | x becomes `1−x`, anatomical left/right swap | Named wrist fixture verifies both side labels. Automatic mirroring stays off. |
| Source frame-rate reduction retaining common frames | Coordinates of common frames unchanged; timestamps retain source PTS | Even-index subsampling matches root-relative positions. It does not establish temporal accuracy for discarded frames. |
| Camera rotation/viewpoint change | **No invariant claim** for same-view 2D | A 90° transformed point differs; arbitrary display metadata rotations fail in decoder. Cross-view comparison remains unsupported. |

This matrix verifies the declared coordinate behavior, not movement-quality
equivalence under different cameras or subjects. Real sources in Plan 2 are
both side views of what appears to be the same subject.

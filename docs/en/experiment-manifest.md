# Frozen sample manifest

[Polski](../pl/experiment-manifest.md)

`src/motion_bulbulation/experiment_manifest.py` freezes `data/poc/manifest.json` from the S2.3 audit. It rechecks source hashes and annotation agreement before writing. A changed source is rejected; a different existing manifest requires a new output directory. Repeating the command preserves identical content and its semantic SHA-256.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc freeze-manifest
.venv/Scripts/python.exe -m pytest -q
```

All 40 performances and 80 camera cases remain recorded. IDs use `PM_038-r001-c17`. Participant 4 supplies development cases, participant 5 held-out cases. Both views of a performance keep the same partition. The earliest eligible correct development repetition supplies each camera/orientation group; grouping preserves the raw `cam17_orientation` label without inventing Camera18 orientation tags.

The selected references are PM_038 repetitions 1 and 11, each in both cameras. Both views of these performances are excluded from scored queries. Any nonzero extra-person annotation excludes the affected camera case; mocap errors exclude both views. Missing compatible references or invalid provisional frame bounds also cause explicit exclusion. This yields four references, 33 development queries, 34 held-out queries and nine exclusions. Query eligibility is provisional until pose visibility and identity checks pass.

Development candidate frames 130 and 1380 were inspected in both cameras, with the full exercising person visible. The inspection sheet is `data/poc/manifest-inspection/development-references.jpg`. Selection uses the single annotated performer in the full image; pose adapters must reject ambiguous identity. Held-out images and inference were not used for this selection.

The manifest retains source annotations, camera identity, hashes, original boundaries, reference IDs, exclusions and selection rationale. Its zero-based inclusive video convention is an experimental assumption inherited from the [audit](data-format.md), not verified source synchronization. Reference metrics remain quarantined. Eighteen automated tests pass, including partition isolation, reference leakage, view-specific exclusion, deterministic ordering and rejection of modified sources or annotations.

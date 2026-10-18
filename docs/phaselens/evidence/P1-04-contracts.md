# P1-04 evidence — versioned data and result contracts

**Recorded:** 2026-10-18 UTC  
**Schema version:** `1.0.0`  
**Implementation:** [`src/phaselens/contracts.py`](../../../src/phaselens/contracts.py)  
**Example:** [`configs/contracts/examples/contracts-v1.json`](../../../configs/contracts/examples/contracts-v1.json)

The six required contracts are implemented as validated standard-library dataclasses: `VideoAsset`, `PoseSequence`, `PairSpec`, `AlignmentResult`, `DifferenceEvent`, and `RunManifest`. The example file includes both reference and execution assets and pose sequences. Each object round-trips through JSON-native `to_dict()`/`from_dict()`. The example is illustrative contract data, **not** a real RGB video pair or an experimental result.

Cross-object checks reject mismatched asset/sequence IDs, skeletons, ordered joints, representation types, coordinate frames, units, and source intervals. Pose timestamps must strictly increase. A 3D observation has three finite coordinates and positive visibility; missing depth/joints are represented by `null`, not confident zero-depth coordinates. Result statuses include `ok`, `insufficient_observation`, `ambiguous_alignment`, `unsupported_input`, and `technical_failure`; non-`ok` alignments have no asserted path and require a reason code.

Verification from the repository root:

```text
$ .venv/bin/python -m pytest tests/contracts -q
...............                                                          [100%]
15 passed in 0.03s
```

Tests include valid round-trips plus contradictory units, mismatched joint order, nonmonotone original timestamps, invalid source intervals, out-of-bounds event intervals, invalid alignment paths, and malformed run metadata. The complete field and status semantics are in [`docs/phaselens/contracts.md`](../contracts.md).

**Limits:** Structural validation cannot prove a pose model's geometric accuracy or a video's license. Those need the observation and data-audit checkpoints. The contract does not convert an observed difference into clinical advice.

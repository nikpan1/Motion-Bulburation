# Run provenance and local artifact storage

PhaseLens keeps source videos, pose caches, trained weights and run bundles under
the Git-ignored `.artifacts/` tree. Source code and small, non-sensitive
manifests belong in Git. Media licenses and subject permissions remain a
separate acquisition requirement. A run manifest records metadata and hashes,
not a video or an implied right to redistribute it.

The standard-library `phaselens.reproducibility` module produces a validated
`RunManifest` (`contracts` schema 1.0.0). A caller supplies the configuration,
data and split manifest files, input/output IDs, the seed, and the **actual**
semantic result to hash. The helper records the current Git revision and dirty
state, SHA-256 of configuration/data/split/model when applicable, installed
dependency versions, Python/platform details, and a UTC run time. It assigns a
distinct run ID. Inputs must be checked separately for licensing and content
integrity; hashes do not prove either.

For deterministic replay, compare `semantic_output_sha256` and input hashes,
not `run_id` or `created_at_utc`. A seeded fixture replay is tested in
`tests/reproducibility`; both generated JSON results compare equal and their
semantic hashes match. This proves the current synthetic generator's declared
determinism. Future video decode, pose inference and GPU stages must declare
their own numerical or event-level tolerances, seed behavior and model hashes;
this test does not establish that they are deterministic.

To reproduce the foundational checks on Python 3.12:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m pytest tests/reproducibility
.venv/bin/python -m phaselens.fixtures --out .artifacts/fixtures --seed 20261018
.venv/bin/python scripts/capture_fixture_run.py --fixture local_deviation --seed 20261018
.venv/bin/python -m phaselens data audit --manifest configs/data/development.yaml
```

Retrieve licensed media using the instructions and SHA-256 values in the data
access audit. Compare its digest before using it. The code has no fixed
`/workspace` paths. Copy the relevant configuration and split manifest at run
time or retain their exact hashes and versioned Git revision. Save complete run
JSON in `.artifacts/phaselens/runs/<run-id>/`; a concise evidence summary can be
committed under `docs/phaselens/evidence/`. Avoid storing names, faces,
absolute media paths, or secrets in a tracked evidence summary.

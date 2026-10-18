# P1-10 — Reproducible run capture

Executed 2026-10-18T19:09:11Z in the Python 3.12.14 isolated environment.
The [run-provenance guide](../reproducibility.md) documents ignored storage,
input retrieval and replay. The versioned [actual example RunManifest](P1-10-run-manifest.example.json)
was copied from a local seeded fixture replay; it contains package versions and
hashes but no media, credentials or absolute private input paths. Its
`code_dirty: true` correctly records that the reproducibility implementation
had not yet been committed at capture time.

Commands run from repository root:

```bash
.venv/bin/python scripts/capture_fixture_run.py --fixture local_deviation --seed 20261018
.venv/bin/python scripts/capture_fixture_run.py --fixture local_deviation --seed 20261018
.venv/bin/python -m pytest tests/reproducibility -q
sha256sum docs/phaselens/evidence/P1-10-run-manifest.example.json
```

The two final replay bundles have distinct IDs
`ca4d4b01-efdb-46ff-9c6c-583654f7a3f8` and
`738e340c-2622-498c-b4ba-583469e77f2e`, but the same declared semantic
output SHA-256 `9bca15ee1993d8f9ec57b8405194238a12e35dad35b7c7f51ea35eacff0d25ca`.
Their config, fixture-manifest and synthetic-split hashes also match. The two
reproducibility tests passed. The tracked example manifest has SHA-256
`736cca0bad489b65e820620a985ab8e95c4e10d15a39582e2bb78856ec67dd42`.
The ignored bundle paths follow `.artifacts/phaselens/runs/<run-id>/`.

This checks deterministic **synthetic fixture generation** only. RGB decode,
pose inference, GPU kernels and future model outputs may require documented
numerical tolerances and separate replay tests. No model checkpoint exists, so
`model_sha256` is null in this example.

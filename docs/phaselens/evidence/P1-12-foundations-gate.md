# P1-12 — Foundations integration gate

**Gate result:** passed for starting Plan 2 ingestion on 2026-10-18T19:12:12Z.
This is an engineering-readiness gate, **not** a result for model performance,
clinical correctness, cross-exercise generalization, or a populated research
benchmark.

At the check, the Git worktree was clean. The isolated Python 3.12 environment
contained the editable `phaselens` package, `pytest` and optional annotation
schema validation dependency. P1-01 through P1-11 each have a checked plan
entry and evidence in the [execution log](../../../.ai/Development%20Plans/EXECUTION_LOG.md).
P1-09 was checked under a dated pre-test amendment: metric and selection rules
are frozen for this stage, while **numeric model emission thresholds must be
selected on future validation data before any locked test**.

Commands run from the repository root:

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m phaselens --help
.venv/bin/python -m phaselens data audit --manifest configs/data/development.yaml
.venv/bin/python -c 'from phaselens.data_audit import audit_media; print(audit_media("configs/data/development.yaml"))'
python scripts/docs.py check
git diff --check
git status --short --branch
```

Results: **68 tests passed, 8 subtests passed** in 0.45 s; CLI help exited 0;
split audit returned `ok: true`, `ready: false`, no issues, one declared
engineering RGB pair; byte audit returned `ok: true`, `checked: 2`; the docs
check reported 10 concept reports, two guides, **717 local links** and **232
verified hashes**. `git diff --check` succeeded and `git status` showed only
`## master` before this gate evidence was written. The fixture suite was
previously regenerated under ignored `.artifacts/fixtures/` and its manifest
matched the tracked fixture manifest SHA-256
`e524a2944e1509e96b1b008c799a6ea828cd5ca2aa95ab508beb6b29d0b5c169`.
Both local videos decoded frames and passed SHA-256 inspection in P1-05.

## Handoff and explicit dependencies

Plan 2 can take the two local RGB videos from the [access audit](../data-access-audit.md)
and the validated [contracts](../contracts.md), crop one repetition in each,
then build an observation adapter. The smoke-test videos include analyzer
overlays and have no independent expert technique assessment. Their source
repository grants a project-wide MIT license, but media-specific authorship
and participant permission are not separately established; keep the pair for
internal noncommercial engineering only.

The data audit's `ready: false` must remain visible. Train, validation and
locked-test partitions are empty; pretraining overlap is unknown. Before
model fitting, calibration or any held-out claim, acquire authorized diverse
recordings and independent labels, populate the partitions, check pretrained
corpus overlap where possible, select numeric operating points on validation,
and lock them before test inspection. Full MV-EQA method/code access is also
unresolved, so it is not a measured baseline. None of these dependencies
prevents engineering ingestion in Plan 2; none may be presented as completed.

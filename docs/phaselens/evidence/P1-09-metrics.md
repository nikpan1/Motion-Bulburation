# P1-09 metric checkpoint evidence

**Date:** 2026-10-18 UTC. **Scope:** metric semantics and reference implementation, not a measured RGB experiment.

The specification is [`metrics.md`](../metrics.md); the machine-readable configuration is [`operating_point.json`](../../../configs/evaluation/operating_point.json); the implementation and reference checks are [`evaluation.py`](../../../src/phaselens/evaluation.py) and [`test_metrics.py`](../../../tests/evaluation/test_metrics.py). The evaluator uses only standard-library modules and has no weights, media, or exercise-specific thresholds.

The worked A/B example in the specification yields `TP=2, FP=2, FN=0`, micro F1 `2/3`, macro F1 `0.4`, and false observations/repetition `1.0`. The anchor example yields MAE `0.25 s` with coverage `2/3`. The checked cases include duplicate predictions, empty truth and prediction sets, missing reference or execution observations, maximum-cardinality rematching, zero-baseline false observations, and exactly 20% reduction / five-percentage-point sensitivity loss.

**Verification command (Python 3.12):**

```bash
PYTHONPATH=src python -m unittest discover -s tests/evaluation -v
```

**Observed result:** Python `3.12.14`; 12 tests ran in 0.003 s and all passed. `python -m pytest tests/evaluation -q` was also attempted in the current base environment and returned `No module named pytest`; the same test cases ran successfully with standard-library `unittest`. The project setup checkpoint will install development dependencies in a clean environment.

The integrator additionally ran `.venv/bin/python -m pytest tests/evaluation -q`
on 2026-10-18; it exited 0 with **12 passed in 0.03 s**. The isolated
environment includes the optional development dependencies.

A 0.30 temporal IoU / 0.50 region Jaccard version-1 event-matching rule and an 80% validation recall floor were declared before seeing test data. Method-specific event emission thresholds **cannot yet be selected and locked**: no human-labeled validation cohort or candidate scores are available. The Plan 1 acceptance criterion was amended on 2026-10-18, before any locked-test data existed, to require a predeclared rule now and numeric model calibration from future development/validation scores before the locked test. The configuration says `protocol_predeclared_calibration_pending`. P1-09 is complete as a metric/protocol foundation, but calibration is an explicit later dependency. The research target is a hypothesis and no measured improvement is claimed.

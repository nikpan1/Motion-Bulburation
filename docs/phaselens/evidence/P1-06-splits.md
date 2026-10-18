# P1-06 — Leakage-resistant split evidence

Date: 2026-10-18 UTC. The manifest [`configs/data/development.yaml`](../../../configs/data/development.yaml) declares six partitions, origin/session atomic groups, three locked-test generalization axes, inference-only test references, and unknown pretrained-corpus overlap. The executable audit is [`src/phaselens/data_audit.py`](../../../src/phaselens/data_audit.py); its tests simulate repeated views, sessions, subject and family leakage, label exposure, and allowed isolated axes.

Actual commands and results:

```text
.venv/bin/python -m pytest tests/data -q
..........                                                               [100%]
13 passed in 0.03s

PYTHONPATH=src python -c 'from phaselens.data_audit import audit_manifest; print(audit_manifest("configs/data/development.yaml"))'
{'ok': True, 'ready': False, 'issues': [], 'warnings': ['train and validation partitions are not both populated', 'locked test partitions are unpopulated', 'pretrained-model dataset overlap is unknown until model selection and corpus audit'], 'split_counts': {'development': 2, 'train': 0, 'validation': 0, 'locked_test_new_person': 0, 'locked_test_new_exercise_family': 0, 'locked_test_combined': 0}, 'verified_rgb_pairs_declared': 1, 'schema_version': '1.0'}
```

This proves the **declared engineering slice** has no prohibited group overlap and that the audit detects injected leaks. P1-06 defines and audits partition *rules*, so its design and code checkpoint is complete; `ready: false` is the distinct research-data readiness signal. It does not prove generalization: train, validation, and all locked-test partitions remain empty. Those partitions must be populated with distinct subjects/exercise families and reviewed with actual dataset provenance before model fitting, operating-point calibration or held-out evaluation. The model choice and pretraining corpus are also unresolved, so pretrained overlap remains unknown.

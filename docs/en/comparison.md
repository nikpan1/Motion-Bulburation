# Controlled B0/B1 comparison

[Polski](../pl/comparison.md)

S2.14 implements `comparison.py` and the frozen protocol in [`configs/comparison.json`](../../configs/comparison.json). A0, linear alignment on 101 progress samples, is primary. The initial development DTW paths reached every tested band limit, and minimizing discrepancy alone does not establish better correspondence. DTW radii 5/10/15 remain diagnostic alternatives. No held-out data informed this choice.

## Controls and switches

`compare_pair` accepts B0 visual records, optional B1 reconstructions and their frozen person-model identities. It checks the manifest-selected reference, identical pose model/options/software, exact B1 `observation_sha256` and observation source, unchanged timestamps/frame indices, and actual R1 model hashes. Query and reference from the same person must reuse one R1. The API can represent distinct person-specific R1 models sharing the same base asset; the current execution uses participant 4 only.

Both variants call the same `extract_features`. Native OpenSim coordinates remain separate. Only the declared representation and alignment change; every run stores a common control hash. `variants=("B0",)` or `("B1",)` selects a representation, and `alignments=("linear",)` or `("dtw",)` selects alignment. Defaults run both representations with A0 and all three diagnostic DTW radii. B0 can run without B1 inputs.

`export_comparison` verifies the actual frozen model files, saves both feature pairs, alignment paths and a summary, and copies the protocol into the run directory. A changed protocol, input/model identity or existing artifact checksum requires a new experiment directory. The protocol also records the already selected 10-degree candidate tolerance, 5/10/15 sensitivity values, five-original-frame phase window and deterministic feedback policy for subsequent steps; this step does not implement candidate generation or text rendering.

## Execution and evidence

```powershell
$query = 'data/poc/pose/2e83ccca9c195dc6db176bb7cc1979786cdfa5a65bf446a340d03f168d23c20c/world.json'
$reference = 'data/poc/pose/12f986ed45de33f36ea63ca81d5c69bfeb4d9e15a8a83e1cdd93f5bc640ceaaf/world.json'
$fits = (Get-Content data/poc/runs/s2-13/summary.json | ConvertFrom-Json).runs
$queryFit = ($fits | Where-Object case_id -eq 'PM_038-r002-c17').movement_record
$referenceFit = ($fits | Where-Object case_id -eq 'PM_038-r001-c17').movement_record
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-14 compare-variants --query-movement $query --reference-movement $reference --query-reconstruction $queryFit --reference-reconstruction $referenceFit --person-model data/poc/person-models/p4-k1-native
```

All eight configurations completed for the same 80-frame query and 71-frame reference. `data/poc/runs/s2-14/summary.json` records inputs, models, artifact hashes and paths; `B0-query-features.json`, `B1-query-features.json` and their reference counterparts contain shared features. Each named alignment has a separate JSON artifact.

| Alignment | B0/B1 path length | Query-grid rows with changed reference matches after reconstruction |
| --- | ---: | ---: |
| A0 | 101 / 101 | 0 |
| DTW radius 5 | 126 / 118 | 23 |
| DTW radius 10 | 136 / 129 | 31 |
| DTW radius 15 | 143 / 135 | 34 |

Thus reconstruction changes both features and the optimized DTW correspondence. A0 retains identical temporal matching. These findings do not establish whether either representation gives better corrections. Monocular scale, anatomical mapping and gravity remain unvalidated.

All 126 tests passed on the local host, including provenance/timing/model mismatch rejection, declared switches and frozen-artifact checks. The initial sandbox attempt could not initialize OpenSim's `_simbody` DLL; the full native suite was executed successfully outside that sandbox, with no skipped native checks. `verification.json` preserves both outcomes and the exact error.

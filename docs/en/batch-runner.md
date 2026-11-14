# Development batch runner

The S2.19 runner executes the manifest's development cases with P1 Full, the fixed P4 R1 model and the frozen primary A0 alignment. B0 uses visual observations, B1 uses native OpenSim reconstruction, and B2 validates exactly the same B1 candidates before rendering feedback. Each case has an outcome, including references, exclusions, failed variants and withheld feedback. A completed pipeline does not imply that a suggestion was generated or accepted.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-batch --partition development --person-model data/poc/person-models/p4-k1-native --output-dir data/poc/runs/s2-19
.venv/Scripts/python.exe -m pytest -q
```

Run the identical first command again to verify warm-cache behavior. `--model`, `--manifest`, `--comparison-config`, `--pose-cache`, `--fit-cache` and `--audit` identify the existing inputs; their defaults select the established local artifacts. The partition is mandatory. Held-out execution is rejected before loading inputs, including when the general CLI flag `--allow-held-out` is supplied. S2.26 owns final evaluation.

## Artifacts and recovery

- `batch-config.json` freezes manifest/protocol hashes, pose model checksum, person/model identity, paths, case inventory, selected variants and a smoke-derived timeout before execution. Changing these requires a new output directory.
- `summary.json` and `index.en.html` / `index.pl.html` are updated after every case. `cases/<case>/outcome.json` records stage timings, cache identities, failures and feedback statuses. A rerun preserves the previous summary in `history/summary-NNN.json`.
- Each scored case runs in a subprocess. Its video-pipeline deadline is 20 times the worst available development pose smoke time per frame times the maximum pair length, with a 120-second floor for fitting, validation and reporting. `subprocess.run` kills and waits for a timed-out worker. Workers spawn no child processes. A failed or timed-out case does not prevent later cases from running. Logs and request JSON remain in its directory.
- MediaPipe and native IK retain their content-addressed caches under `data/poc/pose/` and `data/poc/fits/`. B2 cache reuse additionally checks every input hash, model identity, validation policy/revision and the output checksum. Reports are regenerated and verify alignment, candidates, feedback and source provenance.
- `cases/<case>/report/` contains portable bilingual HTML and local evidence. B2 points to the same B1 candidate artifact and actual validation. Available B0 reports survive B1 failures; missing variants have explicit outcomes.
- `reference-diagnostic/<case>/` contains separate native reference movements, shared geometric angles and reference-to-reference alignment. These are not video outputs, calibration inputs or absolute ground-truth error estimates. Units, synchronization and anatomical mapping remain unverified; the summary explicitly records unavailable accuracy metrics.

The Python entry point is `run_batch(dataset_root, manifest_path, protocol_path, person_directory, output, *, partition, model, pose_cache, fit_cache, audit_path)`. Case processing, validation caching and the separate reference diagnostic are isolated functions, allowing later component experiments to reuse the execution structure without changing this frozen experiment.

## Verification

Automated checks cover partition isolation, reference/person identity, configuration changes, failure and timeout continuation, preservation of earlier timing evidence, smoke-derived deadlines and B2 cache integrity.

The first complete batch took **474.74 seconds** with mixed caches: 31/66 pose and 31/66 IK calls were cache hits; all 31 B2 validation calls were new. It produced 40 manifest outcomes: 4 reference entries, 3 exclusions, 31 complete query pipelines and 2 partial query pipelines. Every one of the 33 scored queries has a B0 report. B1/B2 have 31 complete outputs; `PM_038-r003-c18` and `PM_038-r010-c18` have no jointly valid aligned reconstruction observations, so their B0 reports remain available with B1/B2 marked unavailable.

The 31 B2 outputs contain 40 accepted-by-model feedback records, 5 withheld records and 12 within-tolerance records; no actual candidate rejection occurred in this batch. All 33 reference-only diagnostics completed. `verification-first.json` records 5,304 resolved local links and 31 verified unchanged B1/B2 candidate identities with matching actual validation evidence. Headless Edge screenshots `accepted.pl.png`, `withheld.en.png` and `partial.pl.png` were visually inspected. Model acceptance retains the stated limitations, including the recorded 0.182 m maximum landmark displacement in the example. The host test suite passed **189 tests**.

The identical warm rerun took **69.77 seconds**, reusing all 66 pose calls, 66 IK calls and 31 B2 validations. Every case/variant result was unchanged. `cache-verification.json` records these checks; `history/summary-001.json` preserves first-batch timings and `summary.json` describes the warm run. All artifacts are under `data/poc/runs/s2-19/`.

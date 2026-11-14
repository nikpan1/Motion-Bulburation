# Candidate validation with the existing person model

Polish version: [Walidacja propozycji korekt](../pl/correction-validation.md).

S2.16 implements B2 as a filter of the exact B1 candidates. Accepted records retain their IDs, values, order and original ranks. Validation verifies feature, alignment, protocol and reconstruction hashes, the original observation source, and the frozen R1 identity before replaying native OpenSim configurations. It does not regenerate candidates or rescale the person model.

Each candidate describes the reference-minus-observed **mean over five original frames**, rather than the center-frame difference. The validator applies that same geometric change to every configuration in the window and verifies the resulting mean. Native knee coordinates are in radians and differ from the shared geometric knee feature in degrees. A bounded scalar search in the native coordinate range, followed by bisection, finds a configuration reproducing the geometric target through the same `extract_features` function used by B0/B1. Targets are never clipped into acceptance. No root means the target was not realized by this bounded search; multiple roots leave the realization unsupported. Neither outcome establishes anatomical impossibility.

Every frame records proposed independent coordinates, realized native coordinates, range/lock/coupling checks, geometric feature changes and displacements of all eight observation stations. Replay normalizes only tiny stored numerical boundary or lock deviations within explicit tolerances and logs each normalization. Dependent patellar coordinates are reconstructed by OpenSim rather than assigned directly. Acceptance requires all five frames and the mean change to pass. An empty `withheld` input stays distinct from an empty `no_candidate` input.

Ground contact, balance, forces, muscle effort, individual anatomical limits, clinical safety and simultaneous application of multiple candidates remain unsupported. Acceptance means only that the declared model checks passed. The current search changes one knee coordinate at a time; it does not optimize a whole-body correction.

## Verified evidence

The development pair PM_038-r002-c17 versus PM_038-r001-c17 used the unchanged `data/poc/person-models/p4-k1-native/` R1 and the S2.15 B1 candidates at a 10-degree tolerance. Both candidates passed independently over original frames 240..244. Realized mean changes were -27.514 degrees on the right and -23.360 degrees on the left. Maximum station displacements were 0.182 m and 0.155 m respectively, illustrating why passing joint constraints does not establish preserved ground contact.

Controlled native-model targets of 80 degrees passed, 150 degrees failed the bounded realization, and 0.9 degrees produced two roots and remained unsupported. A separate integration test rejects a five-frame candidate when its mean correction produces an unattainable individual-frame target. Tests also cover source/model/hash mismatches, unchanged candidates/ranking, and missing evidence. The full host suite passed: **148 tests**. A sandbox run could not load the OpenSim DLL; the completed host run verified the native code.

Local artifacts are `data/poc/runs/s2-16/validation.json`, `synthetic-limits.json` and `summary.json`. They retain detailed measurements and provenance; generated data is not committed.

## Interface

`validation.validate_candidates(...)` accepts the B1 bundle, original observation, reconstruction, reference features, alignment, protocol and person-model directory. `export_validation(...)` loads these files and writes the validation record. The CLI exposes the same operation:

```powershell
python -m motion_bulbulation --output-dir data/poc/runs/s2-16 validate-candidates `
  --candidates data/poc/runs/s2-15/B1/tolerance-10/candidates.json `
  --query-movement <original-observation-world.json> `
  --query-reconstruction <query-reconstruction.json> `
  --reference-features data/poc/runs/s2-14/B1-reference-features.json `
  --alignment data/poc/runs/s2-14/B1-linear.json `
  --person-model data/poc/person-models/p4-k1-native
```

The authoritative observation and reconstruction paths are recorded in the S2.13 run summary. Feedback must inspect each validation result and its frame reasons: aggregate rejection can mean an unsupported realization, and must not be presented as proof that a movement is unsafe or impossible.

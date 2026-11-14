# Input-only scaling and native inverse kinematics

[Polski](../pl/opensim-ik.md)

S2.13 fits the [existing K1 model](opensim-model.md) with OpenSim's native `InverseKinematicsSolver`, using eight equally weighted observation markers and exact coupling constraints. It does not replace the model with a custom skeleton. The solver minimizes marker discrepancies as described in the [official API](https://opensim-org.github.io/opensim-moco-site/docs/1.1.0/html_user/classOpenSim_1_1InverseKinematicsSolver.html).

## Frozen person model and fitting policy

For participant 4, calibration uses only the cached P1 video estimate from `PM_038-r001-c17`, frames 130 through 144. The median of bilateral hip-to-knee length ratios against neutral K1 gives uniform scale **0.9780066301**. OpenSim applies that scale to all bodies once. The final R1 is `data/poc/person-models/p4-k1-native/`, containing `scaled.osim` and `person.json`; both the reference and query use this same artifact. Its model SHA-256 is `b1db9c145775813ee848564afe820404244ecd6c1cf42401077b0248f424d898`. Calibration hashes, frames, scale ratios, marker weights, coordinate locks and solver settings are frozen in the metadata. A different calibration cannot silently replace it. The earlier `p4-k1/` directory is a superseded local draft.

The 14 free coordinates are pelvis translations, pelvis list/rotation, bilateral hip flexion/adduction and knee flexion, and three lumbar coordinates. Pelvis tilt, axial hip rotations and unobserved distal/arm coordinates remain locked at declared model defaults. The two dependent patellar coordinates stay coupled. These locks are sparse-observation assumptions, not estimates of the person's anatomy. Synthetic recovery and the numerical observation Jacobian support local identifiability only at the tested flexed pose.

Every repetition uses one fixed orthonormal orientation derived from median hip and torso directions in its first 15 consecutive fully valid frames. Per-frame hip centering removes translation. This input-derived orientation supports different camera views without changing R1 scale, but does not establish physical gravity. The transform and centering are saved. Shared knee angles are invariant to this rigid transformation; trunk inclination stays unavailable for video reconstructions.

All eight observations must be valid in a fitted frame; a case needs at least 80% such frames and a valid orientation window. Each frame starts from the model's default state and calls native `assemble`, with accuracy `1e-6`, equal marker weights and no temporal regularization. A failed solver, failed model constraint check or marker-distance RMS above the experimental **0.10 m** threshold withholds that frame's reconstructed positions. This threshold is an integration default in estimated coordinate units, not an anatomical or clinical standard. Native coordinates, residuals and failure reasons remain separate from the shared geometric features.

## Verification

| Check | Observed result |
| --- | --- |
| Synthetic coordinate recovery | Maximum error `1.22e-5` rad/m, below declared `1e-3` tolerance. |
| Synthetic marker-distance RMS | `1.37e-6 m`, below declared `1e-4 m` tolerance. |
| Jacobian at tested synthetic pose | Rank 14/14; no claim of global or every-frame identifiability. |
| Reference `PM_038-r001-c17` | 71/71 accepted frames, 2.99 s solver time, 0.031408 m marker-distance RMS. |
| Query `PM_038-r002-c17` | 80/80 accepted frames, 3.68 s solver time, 0.031439 m marker-distance RMS. |
| Fixed model | Same R1/model hashes; body-local station geometry unchanged before/after fitting. |
| Native joint translations | Hip-to-knee distance stays approximately 0.399075 m; knee-to-ankle distance varies by a few millimeters as the native knee translates. |
| Rerun | Both final fit records reused verified caches. |

These residuals compare reconstructed model stations with estimated visual landmarks, not motion-capture truth. Uniform scaling retains generic proportions and does not validate monocular scale. OpenSim changed model mass from 75.337 to 70.4748 kg during scaling; the values are recorded, unused for dynamics and not measurements of the person. No reference 3D trajectories or held-out observations were used.

`data/poc/runs/s2-13/summary.json` identifies the final R1 and both final cache directories; `synthetic-recovery.json` records recovery and rank evidence. Fit directories under `data/poc/fits/` contain `reconstruction.json`, `features.json`, `diagnostics.json` and checksummed cache metadata. All **117 tests passed**, including missing/unfit observation withholding, fixed scaling, changed assets, source restrictions, rigid-angle invariance and malformed-cache recovery.

## Commands and API

```powershell
$reference = .venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose estimate-pose --case PM_038-r001-c17 | ConvertFrom-Json
$query = .venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose estimate-pose --case PM_038-r002-c17 | ConvertFrom-Json
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/person-models/p4-k1-native create-person-model --movement $reference.world_record --person-id 4
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/fits fit-ik --movement $reference.world_record --person-model data/poc/person-models/p4-k1-native
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/fits fit-ik --movement $query.world_record --person-model data/poc/person-models/p4-k1-native
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-13 ik-recovery
```

`create_person_model(record, model_path, directory, person_id)` freezes R1. `load_person_model(directory)` validates it. `fit_record(record, directory)` returns a reconstruction `MovementRecord` and diagnostics. `export_fit(movement_path, directory, output)` adds verified caching and shared-feature export. Input person identity must match R1; reference trajectories and unresolved units cannot become primary calibration sources.

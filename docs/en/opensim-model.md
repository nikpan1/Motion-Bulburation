# Existing OpenSim model K1

[Polski](../pl/opensim-model.md)

## Asset and execution

S2.12 uses the real `Rajagopal2016.osim` model through OpenSim 4.6 in the existing Python 3.11 environment. The installed package reports build `4.6-2026-06-22-85aaf64`; `uv.lock` pins dependencies. Official [Python installation guidance](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53085346/Scripting+in+Python) supports this installation route.

The [official model package](https://github.com/opensim-org/opensim-models/blob/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Rajagopal/README.txt) is pinned to repository revision `d9b05d470b1a481c222372c85b75772faf8f7792`. The 874820-byte model has SHA-256 `3f5c5f23e486073f2ad2aa4a4967ffe2fcdd582b1e355512bc54f70c36376bf4`. Acquisition verifies this hash. Assets stay under ignored `data/poc/models/`; external display meshes are unnecessary for headless kinematics. OpenSim's package metadata states Apache 2.0. No explicit model-asset license was found in the pinned repository/package, and the original SimTK page returned 403; model redistribution terms remain unverified. This repository does not redistribute the asset.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-12 model-smoke
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-12/custom model-forward --coordinates configs/k1-forward.json
.venv/Scripts/python.exe -m pytest -q
```

## Native structure and observation mapping

The imported model has 22 bodies, 39 generalized coordinates and two linear patellar couplings. `inventory.json` records every body, coordinate range/default/lock/clamp, coupling and observation attachment. Native rotational coordinates use radians and translations use meters. The two dependent patellar coordinates inherit angular units from their knee couplings; their broad placeholder ranges are explicitly omitted from range validation while coupling residuals are checked.

The adapter maps eight observations to parent joint-frame origins: `hip_l/r`, `walker_knee_l/r`, `ankle_l/r` and `acromial_l/r` become the shared hips, knees, ankles and shoulders. Inventory includes each frame path, attached body and body-local offset. These stations approximate joint centers; equivalence to visual skin landmarks is not established.

Rigid body-local stations and joint-center distances are different quantities. The native knee has angle-dependent translations. Hip-to-knee distance remains fixed under the tested knee flexion, while knee-to-ankle distance changes because the chosen stations span that translating joint. Later fitting must preserve model scale and local geometry and report this expected center-distance variation, rather than replace the model with a hinge.

## Verification and limits

Neutral and flexed forward configurations produce finite movement records. Native knee coordinates 0 and 1 rad produce shared geometric flexion of approximately 1.049 and 56.849 degrees, respectively, on both sides. The native coordinate is therefore retained separately from the geometric feature.

Measured API behavior confirms that an unchecked setter can exceed a stored range. Enforced assembly with clamping limits the value, locked subtalar motion remains zero, and assembly realizes the patellar coupling. The adapter additionally rejects out-of-range, locked or dependent-coordinate requests before assembly and reports realized coordinates and residuals. These checks exercise the model's declared constraints, not individualized anatomical limits. See the official [coordinate controls](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089256/Coordinate+Controls+and+Poses).

Artifacts under `data/poc/runs/s2-12/` are `inventory.json`, `forward.json`, `features.json`, `constraints.json` and `summary.json`. All 109 tests passed, including native forward behavior, station rigidity, knee translation, actual constraint behavior, state isolation, changed assets and output overwrite protection. No inverse kinematics, person scaling, force or contact inference is completed by this step. The verified model up-axis applies to synthetic model output only; it does not calibrate a video.

## API

`OpenSimModel` exposes `inventory()`, `evaluate(coordinates)`, `landmarks(state)`, `coordinate_values(state)`, `constraint_report(state)` and `forward_record(configurations)`. `ensure_k1` acquires the pinned asset. A modified model requires its own expected hash and explicit provenance. `model-forward` accepts a JSON list of native-coordinate dictionaries; the sample is in `configs/k1-forward.json`.

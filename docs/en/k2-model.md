# Second existing model: K2

[Polski](../pl/k2-model.md)

S2.23 imports and evaluates the official `RajagopalLaiUhlrich2023.osim` through the same native OpenSim 4.6 adapter as [K1](opensim-model.md). This verifies forward kinematics independently of video fitting. K2 fitting and input-only person calibration belong to S2.25; no existing K1 person models or caches are changed.

## Asset and execution

The [official asset](https://github.com/opensim-org/opensim-models/blob/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Rajagopal/RajagopalLaiUhlrich2023.osim) is pinned to revision `d9b05d470b1a481c222372c85b75772faf8f7792`, 922865 bytes, SHA-256 `8f30d0b64750b87eb7f705907862590535212b4afd7e919faa3fd7d1683d22ec`. `ensure_model(path, "K2")` uses a 60-second network timeout, a 2 MiB payload ceiling and a mandatory hash check. A corrupt cached asset is rejected rather than overwritten. Asset licensing remains unverified as for K1; the downloaded model is not redistributed.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-23 model-smoke --body-model-id K2
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-23/extended model-forward --body-model-id K2 --coordinates configs/k2-forward.json
```

`--body-model` optionally changes the path, not the selected identity or expected hash. Python callers use `ensure_model`, then pass its hash and asset metadata to `OpenSimModel`. `export_model_smoke` and `export_forward` accept keyword `model_id="K2"`; K1 remains the default. `compare_inventories` reports exact field differences in inventoried quantities.

## Measured differences from K1

Both models expose 22 bodies, 39 coordinates, two enforced linear patellar couplings and the same eight observation frame paths. Body names and masses, coordinate names/types/units/defaults/locks/clamps, and coupling definitions match. Ten coordinate ranges differ, symmetrically on the left and right:

| Native coordinate | K1 range, radians | K2 range, radians |
| --- | --- | --- |
| `knee_angle` | 0 to 2.0944 | 0 to 2.44346095279206 |
| `ankle_angle` | -0.6981317 to 0.52359878 | -0.8726646259971648 to 0.8726646259971648 |
| `subtalar_angle` | -0.34906585 to 0.34906585 | -0.610865238198015 to 0.610865238198015 |
| `mtp_angle` | -0.52359878 to 0.52359878 | -0.7853981633974483 to 0.52359878 |
| `pro_sup` | 0 to 1.57079633 | 0 to 2.09 |

The knee observation's femur-local position changes from `[-0.00809, -0.40796, ±0.00275]` m to `[-0.0045, -0.4096, ±0.00175]` m, with positive z on the left. Other observation attachments match. The adapter reads these native offsets rather than copying K1 geometry. For identical neutral/flexed configurations, the largest observation difference was 0.006961 m. This inventory comparison does not claim equality of muscle, force or inertia properties.

Native knee coordinates 0 and 1 rad produced shared geometric knee flexions 0.578835 and 56.834562 degrees, versus K1's 1.048983 and 56.849378 degrees. Native coordinates must therefore remain distinct from geometric features. The additional 2.3-rad knee configuration passes K2's range but is rejected by K1. Ranges and station offsets cannot be forced identical in later comparisons.

## Checks and limits

Both assets run the same tests for import, stations, neutral/flexed geometry, rigid local geometry with native knee translations, range enforcement, locks, coupling, invalid input rejection and repeatability. Direct assignment of `knee_angle_l_beta`/`knee_angle_r_beta` remains unsupported. Changes to locked bilateral subtalar, MTP, wrist-flexion and wrist-deviation coordinates are rejected. Wider stored ranges do not unlock these coordinates. Range/clamp behavior still depends on native constraint enforcement, so the adapter explicitly validates requests.

Artifacts under `data/poc/runs/s2-23/` include `inventory.json`, `forward.json`, `features.json`, `constraints.json`, `summary.json`, `k1-k2-comparison.json` and `extended/forward.json`. They record K2's actual hash and native configurations. The adapter tests passed for both models. This experiment does not establish video reconstruction quality, physical gravity calibration, contact, balance or correction safety.

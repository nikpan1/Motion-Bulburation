# Native reference trajectory import

[Polski](../pl/reference-adapter.md)

`src/motion_bulbulation/reference_adapter.py` imports a selected repetition into separate 3D and 2D `MovementRecord` files. It validates the frozen manifest, audit identity, source hashes, joint labels and annotation boundaries. Held-out imports remain disabled by default.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-7 import-reference --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

The actual run produced `reference-3d.json` and `reference-2d.json`, each covering 80 frames, indices 201 through 280. All selected coordinates, endpoints and the fourth 3D component were compared directly with NPY slice `[201:281]` and matched exactly. All 45 tests pass.

3D positions retain `dataset_native` units and axes without conversion. The fourth component is preserved separately in `extras.native_fourth_component`. 2D positions retain pixel units and camera identity, with unverified projection alignment explicitly recorded. Both outputs use source kind `reference`, preserve native joint names and source hashes, and declare `diagnostic_only: true` and `reference_metrics_ready: false`.

The shared leg mapping is `LeftUpLeg` to `left_hip`, `LeftLeg` to `left_knee`, `LeftFoot` to `left_ankle`, with symmetric right-side mapping. `LeftArm`/`RightArm`, the upper-arm roots, provisionally supply shoulder centers. `LeftShoulder`/`RightShoulder` remain separate native clavicle-chain labels. The mapping rationale and its unverified anatomical status are stored with every record.

This completes the importer and exact-value checks, not resolution of source semantics. The zero-based inclusive slice remains an experimental convention; stored 3D units, global axes, synchronization and 2D display projection remain unresolved. The records support explicitly labeled unit-invariant diagnostics, not verified metric pose accuracy or gravity-based features.

Reusable API: `import_reference(dataset_root, manifest_path, audit_path, case_id, dimension=3)` returns one record; `export_reference(...)` saves both dimensions. Excluded cases require an explicit diagnostic override.

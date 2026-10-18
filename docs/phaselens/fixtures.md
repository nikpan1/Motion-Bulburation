# Controlled correspondence fixtures

This suite supports Plan 1, checkpoint P1-07. It produces **synthetic regional motion signals**, not RGB video, estimated joints, a biomechanical model, patient evidence, or expert safety labels. Each case contains a 4-second reference, an execution, original timestamps, per-channel visibility, and a separate generator oracle. The tracked [manifest](../../configs/fixtures/manifest.json) is the suite specification; full generated arrays belong in ignored `.artifacts/fixtures/`.

Run from the repository root after installing the project, or use `PYTHONPATH=src` during development:

```bash
python -m phaselens.fixtures --out .artifacts/fixtures --seed 20261018
python -m unittest discover -s tests/fixtures -v
```

The generator has no model downloads and needs only Python's standard library. A case is also available as `phaselens.fixtures.generate_fixture("local_deviation")`. The default writes 101 samples per side, with deterministic 0.001-unit execution noise. The five named channels are abstract 2D signals associated with body regions. Their values are arbitrary normalized coordinates; they are not joint centers, angles, calibrated 3D positions, or a proof of physically possible movement.

| Case | Known transformation and labelled region/time | Observed class | Correspondence oracle and limitation |
| --- | --- | --- | --- |
| `global_speed` | Uniform 4.0 → 2.8 s rescaling; whole body, reference phase 0–1 and execution 0–2.8 s | Task dependent | Monotone exact generating phase. Faster movement is **not** automatically acceptable: the exercise prescription may require a cadence. No forces or inertia. |
| `start_offset` | 0.6 s leading neutral pose; whole body, execution 0–0.6 s | Nuisance | Prefix has no corresponding exercise phase; remaining 4 s map exactly. Natural preparation is absent. |
| `local_deviation` | Smooth right-upper-limb displacement, peak 0.16 units; reference phase 0.45–0.70, execution 1.8–2.8 s | Observed difference | Monotone phase identity. The additive displacement ignores limb lengths; relevance is unknown. |
| `shortened_hold` | Reference hold phase 0.25–0.45 lasts 0.8 s; execution hold lasts 0.32 s at 1.0–1.32 s | Observed difference | Monotone piecewise-linear phase map. Shortness is observed, but whether it violates the task needs a prescription. |
| `omitted_phase` | No execution frames for reference phase 0.45–0.70, whole body | Observed difference | Partial monotone map with an explicit gap, **not** interpolated matching frames. Stitching can introduce a nonphysical discontinuity. |
| `reordered_movements` | Reference intervals 0.45–0.70 and 0–0.25 appear in reverse order; whole body, execution 0–2.8 s | Observed difference | Known generating map is nonmonotone. A monotone DTW path cannot express it. Stitching is not dynamically valid. |
| `occlusion` | Right-upper-limb values are null over reference phase 0.40–0.60, execution 1.6–2.4 s | Observation gap | Time correspondence remains monotone, but the region must not be scored as a deviation from absent evidence. The exact mask is simpler than real detector uncertainty. |
| `repeated_ambiguous_pose` | Two identical abstract cycles within one repetition; repeated poses over phase 0–1 | Alignment ambiguity | Generator provenance records phase, but the *observable* local phase oracle is null: identical poses cannot be uniquely indexed without temporal context. Exact repetition exaggerates the ambiguity. |

The `oracle.expected_reference_phase_per_execution_frame` field is the comparison target when identifiable from the controlled setup. `generation_reference_phase_per_execution_frame` records how samples were built, even when observable correspondence is ambiguous. Consumers must not treat the latter as a measurable label in the ambiguous-pose case. For omitted phases, the labelled time interval exists on the reference only and `affected_execution_intervals_s` is empty. The reference interval is expressed in normalized phase, whereas execution intervals use seconds. None of these generator labels estimates clinical significance or justifies a correction recommendation; those require task context and expert evidence.

The earlier [DTW demonstration](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md) is a useful regression reference for speed variation and local residuals. It is **not** this benchmark: it lacks omitted phases, order changes, missing observations, and explicitly ambiguous poses. Its result numbers remain synthetic demonstration results, not baseline scores on this suite. Future benchmark reports must name the generator version, seed, sampling rate, case set, comparator, and limitations; variants derived from one generated or real recording must remain in the same data partition.

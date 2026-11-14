# Reference-deviation candidates

[Polski](../pl/corrections.md)

S2.15 implements one deterministic rule in `corrections.py`: `knee-deepest-reference-deviation-1`. `generate_candidates(query, reference, alignment, protocol, tolerance_deg=...)` works identically for B0 and B1 feature records. It checks the original feature hashes stored in the selected alignment and the frozen protocol when the alignment belongs to a controlled comparison.

## Phase and evidence

Each usable side needs at least 80% valid observations in both records. The phase center is the earliest original query frame with maximum mean flexion of the eligible knees. If only one side qualifies, the recorded phase explicitly declares that fallback. The centered window must contain exactly five consecutive, valid **original frames**. A peak near a boundary or invalid window is withheld rather than relocated to a more convenient phase.

For each of those five frames, the rule finds its fractional query-grid position. It takes the median reference-grid match at each bounding query-grid index and interpolates that monotonic correspondence. It then samples the original reference feature directly at the resulting time. Every query frame/value, grid match set, median, interpolation weight, reference frame bracket and original reference value is retained. Invalid reference samples, missing frames or an invalid native interval between sparse mapped samples withhold the affected side.

`observed_deg` and `reference_deg` are arithmetic means of those five values. The signed adjustment is **reference minus observed**. A candidate exists only when its magnitude exceeds the chosen tolerance plus a numerical epsilon of `1e-9` degrees. Positive means `increase_flexion`; negative means `decrease_flexion`. The frozen primary tolerance is 10 degrees, with sensitivity values 5/10/15. Candidates rank by absolute discrepancy, then left before right for ties.

The record also retains `center_observed_deg` and `center_reference_deg`: model validation must not confuse a five-frame mean with the geometry of the center frame. Candidates include their rule, side, phase, magnitude, source/evidence hashes and deterministic ID. Within-tolerance and unreliable cases return explicit reasons. B2 validation is not implemented in this step.

These are deviations from one selected recording. They do not establish that an exercise is incorrect or that a proposed adjustment is appropriate.

## Execution and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-15/B1/tolerance-10 generate-candidates --query-features data/poc/runs/s2-14/B1-query-features.json --reference-features data/poc/runs/s2-14/B1-reference-features.json --alignment data/poc/runs/s2-14/B1-linear.json --tolerance 10
```

The real development pair produced two candidates in each B0/B1 run at all three tolerances. Both variants selected original query frames 240 through 244, centered on frame 242. Results are stored in `data/poc/runs/s2-15/<variant>/tolerance-<value>/candidates.json`; `summary.json` contains all six runs.

| Variant | Left mean adjustment, degrees | Right mean adjustment, degrees | Direction |
| --- | ---: | ---: | --- |
| B0 | -22.891 | -29.529 | Decrease flexion |
| B1 | -23.360 | -27.514 | Decrease flexion |

All 138 tests passed on the local host, including positive/negative offsets, the threshold boundary, original-frame evidence arithmetic, gaps and invalid deepest phases, explicit single-side fallback, sparse reference interval checks, DTW correspondence, ranking and source mismatch rejection.

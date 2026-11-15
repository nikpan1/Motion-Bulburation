# S4 results

[Polski](../../pl/development/s4-results.md)

S4 presents one cue from the highest ranked supported proposal. It opens the assessed segment in both original clips and shows the estimated comparison and simulated effect in expandable details. The knee is marked in the 2D overlay when the observation is available. Other selected cues can be opened individually.

## Evidence and replay

- The [frozen baseline](../../../configs/s4/baseline.json) links seven original renderer and viewer files, nine saved conditions, their protocol and evidence digests, and the original clip hashes and frame boundaries. The original file digests were reproduced from Git and the [S3 panel](../../../data/poc/s4-baseline-viewer/index.html) was exported with the archived assets.
- The S4 build uses saved S3 records. It verifies their digests, source chain, paired knee measurements, selected model change and exact saved video times. The [main cue record](../../../data/poc/runs/s4/PM_038-r018-c18/P1-K1-linear.json) includes the exact episode and proposal IDs, source hashes, and JSON pointers.
- The four demonstration recordings produced five selected results, three unavailable alignments and one successful comparison without a qualifying interval across nine conditions. Regenerating the 66 historical P4 conditions produced 29 selected results, 32 unavailable alignments, four results with insufficient support and one comparison without a qualifying interval. These are technical counts on existing development footage.
- The [S4 browser check](../../../data/poc/runs/s4/browser-check.json) verified exact timing in the two clips, playback up to each recorded segment boundary, language switching, extra cues, a withheld alignment and a restored link. Separate synthetic tests covered an ambiguous phase, insufficient improvement, inconsistent evidence and a processing error.

## Qualitative review

| Recording and comparison | What the reviewer saw in the result | Change made |
| --- | --- | --- |
| `r018-c18`, P1/K1 linear | Left knee, less bend near the bottom. The matched stills show the low position in both recordings. The saved average changes from 77.7° to 66.3° against 49.4° in the reference. | Lead with the movement cue. Put averages and the separate peak 12° native change in details. Mark the supported knee on the matched stills. |
| `r018-c18`, P2/K2 linear | Right knee, less bend near the bottom. Its own comparison gives 98.2°, 86.8° and 64.6° using the model joint angle. | Expose the disagreement for the same recording. Preserve the method and the definition of each measurement alongside its result. |
| `r019-c17`, P1/K1 linear | More right-knee bend during lowering. The sequence shows the transition from standing towards knee bend. The wide camera view makes the side harder to identify by sight alone. | Use the exact paired segment and highlight the knee when the 2D observation exists. |
| `r002-c17`, P1/K1 linear | Less left-knee bend near the bottom. An additional right-knee cue concerns about 0.07 seconds. | Keep the short cue under the list of separately tested changes and suggest a still or slower replay. |
| `r015-c18`, P1/K1 linear and DTW | The linear primary falls in the second half of the rise. DTW completes the comparison and finds no qualifying interval. Other clips have a separate alignment failure. | Say “keep your right knee slightly more bent” during the supported part of the rise. Use different messages for a completed comparison and a failed time match. |

The [matched stills](../../../data/poc/runs/s5/browser/review-stills.jpg) support review of movement phase. The visible body position and saved evidence allow editorial and technical checks. The side choice remains sensitive to the pose estimator and model, and short intervals may be hard to act on.

## Study and rollout

The frozen pilot targets 24 Polish readers. Counterbalance panel order and rotate selected and no-cue scenes so that each reader sees one version of a scene. Ask for side, direction, timing and reason before opening the evidence. Ask no-cue readers why the suggestion was withheld and what can be inferred about the movement. The answer key is the frozen case evidence. Score the four selected-scene items together, and record time to find the fragment, perceived usefulness and mistaken interpretations separately. Two independent squat reviewers would assess cue appropriateness on the same clips. The [stage specification](s4-user-explanations.md) defines the thresholds for changing the default.

S4 is enabled in the demonstration and remains opt-in for ordinary S3 exports. The local qualitative review found concrete wording and navigation improvements. The participant pilot and independent squat review remain open, so comprehension gains and cue appropriateness are inconclusive.

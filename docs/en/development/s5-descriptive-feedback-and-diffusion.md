# S5. Descriptive feedback and optional motion animation

[Polski](../../pl/development/s5-descriptive-feedback-and-diffusion.md)

| Field | Value |
| --- | --- |
| Status | Partial · [S5 results](s5-results.md) |
| Objective | Offer a text-only result with a clear explanation and an optional companion animation that illustrates the same movement change. |
| Starting point | [Saved corrections and evidence from S3](s3-results.md) and the [explanation contract planned in S4](s4-user-explanations.md). |
| First scope | The existing squat and supported knee cues, in Polish and English. Start animation trials with the full-body P1/K1 replay. |

## Descriptive text output

The text mode returns one short cue and a plain reason. Name the side, describe what to change and refer to a recognizable part of the movement, such as lowering, the lowest position or rising, when that phase is supported. If the analysis cannot place the difference in a recognizable phase, mention only what the evidence supports. When no cue was selected, give a short reason in everyday language. Keep times, frame numbers, angles, coordinates and scores in the evidence records. The text is complete on its own, including when animation is disabled, unavailable or fails.

> Near the bottom of the squat, try bending your left knee a little less. The comparison suggests it bends more than in the same part of the reference squat.

Use the saved case `PM_038-r018-c18` and its selected P1/K1 linear proposal as the first example. Use reviewed Polish and English wording tied to the saved side, direction, phase and comparison. Derive both the text and the animation request from the same proposal ID. FormCoach provides an example of the writing style through brief, actionable expert annotations for paired exercise videos. The reference named “CSSFL” has not been identified. [FormCoach, section 3.1](https://arxiv.org/html/2508.07501v3#S3.SS1)

## Optional diffusion animation

Use the public **Diffusion Noise Optimization (DNO)** implementation with the authors' pretrained MDM weights with EMA. DNO starts from an existing motion and supports joint targets at selected frames. Derive those targets from the saved model-evaluated correction so the animation illustrates the same knee, direction and part of the squat as the text. The repository provides a pose-editing example and outputs joint trajectories and stick-figure renders. [DNO project](https://korrawe.github.io/dno-project/) · [Official implementation and weights](https://github.com/korrawe/Diffusion-Noise-Optimization/tree/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc)

MDM supplies the diffusion model. Its official editing script can fill a span of the full motion or edit the upper body while keeping the legs fixed. DNO adds explicit joint position targets at selected frames, which lets S5 pass in the target from the evaluated knee correction. This is the basis for the choice in the plan. The result on our squat still needs to be verified in S5.3 and S5.4. [Official MDM editing code](https://github.com/GuyTevet/motion-diffusion-model/blob/main/sample/edit.py#L67-L83) · [DNO pose editing](https://github.com/korrawe/Diffusion-Noise-Optimization/blob/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc/sample/dno_helper.py#L86-L111)

MotionBERT already lifts 2D observations to 3D in the project's P2 route. Its normalized H36M17 track would need an adapter and a verified conversion to the 22-joint motion representation used by DNO before it could supply an animation. S5 starts from the saved P1/K1 full-body replay and its evaluated correction. [MotionBERT project](https://motionbert.github.io/) · [Existing P2 adapter](../p2-adapter.md)

Run DNO on demand in a separate local GPU environment. The adapter starts with the saved full-body reconstruction and the model-evaluated target motion. Convert both using the same joint mapping, coordinate convention, scale and time mapping for the HumanML3D representation. The upstream example uses 22 joints at 20 fps, fixed demo lengths and targets, and `--load_from` reads an encoded tensor in `optimized_x.pt`. Build the adapter for the project's own motion and episode boundaries. Verify conversion on an unedited repetition first, measuring drift from conversion alone. Return generated points to the original time base and refit to the same person-specific OpenSim model with the original calibration for validation. The code uses the MIT license. Record the checkpoint checksum, the runtime and terms for the weights and any required body assets during setup. [Input and inference code](https://github.com/korrawe/Diffusion-Noise-Optimization/blob/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc/sample/gen_dno.py) · [Joint targets](https://github.com/korrawe/Diffusion-Noise-Optimization/blob/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc/sample/dno_helper.py) · [License](https://github.com/korrawe/Diffusion-Noise-Optimization/blob/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc/LICENSE)

Offer a synchronized original and generated stick-figure view as a separate action. Before showing an animation, verify that the knee changes in the intended direction inside the selected interval and that its effect remains within the accepted correction bounds. Check continuity and model constraints, plus drift for supported joints outside the target and for frames outside the interval. Compare with both the unedited repetition and the existing deterministic model replay. Freeze tolerances after checking conversion and before comparing the generated variants. Label successful output “Generated example”. When no candidate passes, keep delivering the text and record the reason for the missing animation.

## Steps

| ID | Status | Action | Depends on | Expected output | Completion criterion | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| S5.1 | Done | Specify and implement the text-only result. | S4 message contract | Polish and English output mode based on the saved primary cue and evidence. | Selected and withheld cases return a readable standalone message with no technical measurements in the text. Both languages preserve supported side, direction, phase and reason. A missing phase produces no invented phase. | [Standalone results](../../../data/poc/runs/s5/results/) |
| S5.2 | Done | Reproduce DNO with the published weights. | None | Isolated GPU setup and a run record under `data/poc/runs/s5/`. | Run the authors' pose-editing example, verify that it exports a before-and-after skeleton, and record setup steps, revision, asset hashes, runtime and peak GPU memory. | [GPU run](../../../data/poc/runs/s5/dno/demo-04/reproduction.json) |
| S5.3 | Partial | Adapt a project repetition and its saved correction for DNO. | S3 full-body replay, S5.2 | Conversion and edit adapter with source and target hashes, time mapping, masks and pinned inference settings under `configs/s5/`. | Start from the recorded repetition. Verify left/right and time mapping through a no-edit conversion round trip, then produce a candidate for the selected knee and interval on at least one saved example. | [Conversion and refit checks](../../../data/poc/runs/s5/dno/r018-conversion/native-refit.json) |
| S5.4 | Partial | Validate and show the optional animation. | S5.1, S5.3 | A validation report and optional synchronized stick-figure replay in Motion Lab. | Check target effect, preservation of unrelated motion and model constraints with the frozen tolerances. At least one saved squat case passes for demonstration. Text is identical when the animation is omitted or fails. Record failed cases and reasons alongside accepted ones. | [S5 results](s5-results.md) |
| S5.5 | Done | Build and review the end-to-end walkthrough. | S4, S5.1 | Interactive Motion Lab with recorded pairs and selectable variants. | Exercise all nine stages in a browser and report concrete feedback improvements on real footage. | [S5 results](s5-results.md) |

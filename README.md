# Motion-Bulbulation

Motion-Bulbulation analyzes human movement during exercise using computer vision. It compares a person’s movement with a reference recording of the same exercise to identify where in the movement a change may be needed. It uses a biomechanical model to check proposed adjustments against joint movement limits, then shows what to change and explains why.

Project concept ([English](docs/en/concept.md), [Polski](docs/pl/concept.md))

Initial data ([English](docs/en/data.md), [Polski](docs/pl/data.md))

## Local proof of concept

The local Python pipeline compares recorded movement, uses OpenSim to reconstruct it, generates traceable correction proposals and exports bilingual HTML reports. It integrates MediaPipe Full, YOLO26s Pose with MotionBERT, and the Rajagopal2016 and RajagopalLaiUhlrich2023 body models. Current findings and limitations are documented in the [results](docs/en/poc-results.md) ([Polski](docs/pl/poc-results.md)); implementation status is tracked in the [S2 plan](docs/en/development/s2-poc.md) ([Polski](docs/pl/development/s2-poc.md)).

Follow the [environment setup](docs/en/runtime.md) ([Polski](docs/pl/runtime.md)) and [development batch instructions](docs/en/batch-runner.md) ([Polski](docs/pl/batch-runner.md)). The alternative pose route uses a [separate GPU environment](docs/en/p2-feasibility.md) ([Polski](docs/pl/p2-feasibility.md)). Generated data, model weights and local environments remain outside Git.

The [complete variant matrix](docs/en/variant-matrix.md) ([Polski](docs/pl/variant-matrix.md)) separates development and held-out results. MotionBERT's unresolved physical scale is retained explicitly: normalized biomechanical diagnostics do not complete its missing primary metric calibration. Model checks and exact text-to-evidence consistency do not establish correction quality.

## Concept visualizations

For replaying implemented results, use the [interactive experiment viewer](docs/en/interactive-viewer.md) ([Polski](docs/pl/interactive-viewer.md)): synchronized videos, animated 2D/3D representations, biomechanical reconstruction, alignment and traceable correction outcomes.

The [latest Motion Lab walkthrough](docs/en/development/stabilized-phase-replay.md) ([Polski](docs/pl/development/stabilized-phase-replay.md)) shows pose stabilization, synchronized phase replay, bilingual feedback and the recorded diffusion experiment status. It uses local clips and saved analysis artifacts.

### How it works

![Concept illustration of exercise video comparison and corrective feedback](papers/concept/images/dzialanie.png)

### System architecture

![Concept diagram of the motion analysis and feedback system](papers/concept/images/architektura.png)

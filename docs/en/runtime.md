# Local execution

[Polski](../pl/runtime.md)

## Running the implemented PoC

The pipeline exposes separate commands for pose estimation, feature extraction, alignment, native model fitting, candidate validation and report generation. See the [development batch](batch-runner.md) for the initial P1 pipeline and the [final variant matrix](variant-matrix.md) for both pose routes and body models, including the separate nonmetric P2 diagnostic.

With the documented environments, model assets and frozen sample manifest already prepared, run the complete experiment from the repository root:

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-26 run-matrix
```

The command verifies existing evidence on a rerun and writes bilingual local indices under the output directory. The matrix documentation explains incomplete primary cells and distinguishes completed execution from usable reconstruction. This command uses the held-out partition under its frozen protocol; changed experimental settings require a separate declared experiment.

## Environment

S2.1 establishes an installable Python package, a validated TOML configuration and a command-line entry point. `check-config` validates configuration and writes its provenance. S2.2 adds a [real MediaPipe inference check](pose-feasibility.md) through `pose-smoke`.

Use Python 3.11 in a project-local environment. The verified interpreter is CPython 3.11.15, provisioned with uv. MediaPipe's current [Python setup guide](https://developers.google.com/edge/mediapipe/solutions/setup_python) lists Python 3.9 through 3.14; choosing 3.11 here is a compatibility starting point for the planned integrations, not a claim that 3.14 is unsupported. Model-specific dependencies are checked in their respective S2 tasks.

From the repository root in PowerShell:

```powershell
$env:UV_PYTHON_INSTALL_DIR = Join-Path (Get-Location) '.python'
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.uv-cache'
uv python install 3.11 --no-bin --no-registry
uv sync --frozen --link-mode copy
.venv/Scripts/motion-bulbulation.exe --help
```

The managed interpreter, virtual environments and caches are ignored by Git. On the current restricted Windows session, creating uv's interpreter link required an elevated tool invocation; the installation remains inside the project and the command disables global executable and registry registration. `uv.lock` pins runtime and development dependencies, including MediaPipe and OpenCV contrib for S2.2.

## Configuration command

```powershell
.venv/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-1 check-config
```

The equivalent module entry point is `.venv/Scripts/python.exe -m motion_bulbulation`. Configuration paths in `[paths]` resolve against the TOML file's directory. `--output-dir` resolves against the current working directory and overrides `paths.output_root`.

The command writes `configuration.json`, including the normalized configuration, package version and source configuration SHA-256, then prints a JSON result. It checks required fields, types, unknown options and disjoint participant IDs. It does not yet verify dataset existence or semantics. Errors go to stderr with exit code 2, including a suggested correction for a missing configuration file; successful validation returns 0.

## Verification

```powershell
.venv/Scripts/python.exe -m pytest -q
```

S2.1 verification: five tests passed, covering help without a configuration, missing configuration without output writes, path resolution and output override, overlapping participant IDs and malformed TOML. The missing-path CLI invocation returned 2 with an actionable message and no traceback.

A separate fresh environment also installed the built package and ran both help and configuration validation:

```powershell
uv venv .venv-check --python 3.11
uv pip install --python .venv-check/Scripts/python.exe .
.venv-check/Scripts/motion-bulbulation.exe --help
.venv-check/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-1-fresh check-config
```

Local verification outputs are under `data/poc/runs/s2-1/` and `data/poc/runs/s2-1-fresh/`. All generated data remain excluded from Git.

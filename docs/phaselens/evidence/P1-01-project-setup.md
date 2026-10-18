# P1-01 — Installable project setup

Execution date: 2026-10-18 UTC. Python: 3.12.14. The project uses an isolated
`.venv` and a PEP 517 editable install; neither the package import nor CLI help
downloads weights or starts a service. The package itself has no runtime
dependencies. `pytest` is an optional development dependency.

Commands run from the repository root:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m phaselens --help
.venv/bin/python -c 'import phaselens; print(phaselens.__version__)'
.venv/bin/python -m pip show phaselens pytest
.venv/bin/python -m pytest tests/test_project_setup.py -q
```

The first install attempt failed because the command sandbox could not connect
to the configured HTTP proxy. Repeating the same pip command with enabled
network access succeeded, building and installing `phaselens 0.1.0` and
`pytest 9.1.1`. The help command returned 0 and printed the data audit command;
the import returned `0.1.0`. The setup tests returned `3 passed in 0.04s`.

No absolute workspace path is encoded in the package. The final CLI will grow
in later plans; this checkpoint tests only the project foundation.

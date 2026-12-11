# Installation

Feature Builder targets Python 3.13+ on macOS and Linux:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

The developer install adds Ruff, mypy, pytest, pytest-cov, and build. Git is
needed for planned repository integration. `gh` and Codex CLI are optional for
the currently read-only diagnostics and are not installed by this project.
Authenticate with their official tools; never put tokens in Feature Builder
configuration.

`make bootstrap` performs the editable install. No background service,
container engine, external database, or API credential is required.

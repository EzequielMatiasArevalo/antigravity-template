---
trigger: glob
globs: "**/*.py, **/pyproject.toml, **/ruff.toml"
---

# Python rules

- **Environment**: use `uv` (`uv sync`, `uv run <cmd>`, `uv add <pkg>`). Never `pip install` into
  the system interpreter. If a cloned repo uses Poetry, PDM, Conda, or pip-tools, follow that repo.
- **Style & types**: `ruff check` + `ruff format` (respecting `pyproject.toml`). Add type hints on
  all public functions and data boundaries; run `mypy` or `pyright` when configured.
- **Structure**: `src/` layout for packages; pure functions for core transforms; isolate side
  effects (I/O, network, clocks, randomness) at the edges so they are injectable in tests.
- **Tests**: `pytest`, mirroring the source tree, shared fixtures in `conftest.py`,
  `@pytest.mark.parametrize` over copy-paste. Mark slow/integration tests (`@pytest.mark.slow`) so
  the inner TDD loop stays sub-second.
- **Errors & logging**: raise specific exceptions; never use bare `except:`; use structured
  `logging` (no `print` in library/production code). Never log secrets or PII.
- **Configuration**: load settings via env vars / `pydantic-settings`; never hard-code paths,
  credentials, or cloud account/project IDs.
- **Dependencies**: add via `uv add` (regenerates lockfile); never hand-edit `uv.lock` or
  `poetry.lock`; justify new heavy dependencies.

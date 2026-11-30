# Project Guidance

Project-owned knowledge the generated `AGENTS.md` entrypoint must not own.
Structured tracking stays in `nb`.

## Purpose

**emcd-vibe-linter** (`vibelinter`) is a LibCST-based Python linter focused on
code-quality rules often overlooked by Ruff/Flake8/Pylint (such as blank-line
elimination in function bodies and import-hub / import-spaghetti enforcement).

This project is in **maintenance mode**.

## Tech Stack

- **Language:** Python 3.12+ (stdlib `tomllib`, `typing-extensions`)
- **Parsing & Analysis:** LibCST (`libcst`), `wcmatch`
- **CLI & Foundations:** `emcd-appcore[cli]` (Tyro), `absence`, `accretive`,
  `dynadoc`, `frigid`
- **Build & Packaging:** Hatch (`hatchling`), PyInstaller standalone executables
- **QA & Docs:** Ruff, isort, Pyright, Vulture, Pytest + Coverage, Sphinx,
  Towncrier

## Notes

- Rules are implemented as LibCST visitors under `sources/vibelinter/rules/`
  using `VBLxxx` codes and registered via `RuleRegistryManager`.
- `pyproject.toml` dogfoods `vibelinter check` inside the `linters` script;
  keep `sources/vibelinter/` clean under both Ruff and `vibelinter`.
- Historical design docs, ADRs, test plans, and OpenSpec files live under
  `documentation/architecture/` (with `openspec -> documentation/architecture/openspec`).
- Legacy notes under `.auxiliary/notes/` are retained as historical reference
  while in maintenance mode.

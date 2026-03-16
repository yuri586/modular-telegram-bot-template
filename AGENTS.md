# AGENTS.md

## Repository boundaries

- This repository has two main layers:
  - `template/base` = reusable platform/core
  - `product/booking` = booking product layer
- Do not mix platform work and product work in one change unless explicitly requested.

## Default behavior in this repository

- Default to review, analysis, and explanation.
- Do not edit files or run mutating commands unless the user explicitly asks for code changes.
- When asked to change code, prefer the smallest safe fix.

## Architecture rules

- Profile-specific content belongs in `profiles/*`.
- Generic booking behavior belongs in `plugins/booking/*`.
- Shared platform logic belongs in reusable core modules / template layer.
- Do not move niche-specific wording or behavior into generic booking code.

## Project workflow

- Keep changes narrow.
- Do not do broad refactors unless explicitly requested.
- Preserve booking guards, payment guards, and operator safety.
- Do not silently weaken status transitions or slot safety behavior.

## Project checks

Run checks in this order:

1. `python -m compileall -q .`
2. `ruff check .`
3. `mypy app.py common config.py database handlers keyboards middlewares plugins utils tests`
4. `python -m pytest -q`

If something fails:
- fix only the minimal necessary code
- do not refactor unrelated areas
- rerun the same checks

## Git rules

- Prefer short-lived branches and PR-style changes.
- Do not commit directly to long-lived branches unless explicitly requested.
- One change = one topic.

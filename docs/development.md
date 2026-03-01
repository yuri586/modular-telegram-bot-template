# Development Checks

## Install

```bash
pip install -r requirements.txt
```

## Migrations (Alembic)

```bash
alembic upgrade head
```

Create a new revision:

```bash
alembic revision -m "describe change"
```

## Seed Demo Data

```bash
python -m database.seed
```

## Tests

```bash
pytest -q
```

## Lint

```bash
ruff check tests
```

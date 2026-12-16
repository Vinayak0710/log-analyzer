# Project Rules

## Stack
- Python 3.12, Flask, Jinja2 templates, SQLite via Python's built-in `sqlite3` module.
- No ORM, no JavaScript frameworks, no extra libraries unless asked.

## File responsibilities
- `app.py` = routes only
- `parser.py` = pure parsing functions (no Flask, no database)
- `db.py` = all SQLite access
- `templates/` = HTML
- `sample_logs/` = test inputs
- `tests/` = pytest tests

## Configuration
- Database path comes from the environment variable `DB_PATH` (default: `data/logs.db`).
- The app listens on host `0.0.0.0`, port `8000`.

## Code style
- Keep code short and readable.
- Add brief comments explaining WHY, not WHAT.

## Scope & process
- Change only what is asked for. Do not add features not requested.
- After every change, list: files changed, why, and exactly how to verify it.
- Never delete or rewrite files that were not mentioned without asking first.
- Never run `git commit`; the user commits themselves after reviewing.

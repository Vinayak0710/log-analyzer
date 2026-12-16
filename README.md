# Log Analyzer

A small web app for quickly triaging application logs during support investigations: upload a `.log`/`.txt` file, see per-level counts, filter entries, and spot the most repeated errors.

## Features

- Upload `.log` / `.txt` files up to 5 MB (UTF-8, invalid bytes replaced)
- Per-level counts with distribution bars, including `UNPARSED` lines
- "Top repeated problems": most frequent ERROR/CRITICAL messages
- Filters: level, time range, keyword — results capped at 500 rows
- Upload history persisted in SQLite; unmatched lines kept, never dropped

## Run with Docker

```bash
docker compose up --build
```

Open http://localhost:8000. Stop with `docker compose down`. Uploaded data persists in `./data` on the host.

## Run tests locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Project structure

- `app.py` — Flask routes only
- `parser.py` — pure log-line parsing (no Flask/DB)
- `db.py` — all SQLite access
- `templates/`, `static/` — HTML and CSS
- `sample_logs/` — sample inputs for manual testing
- `tests/` — pytest tests
- `Dockerfile`, `docker-compose.yml` — container setup

## Supported log format

`YYYY-MM-DD HH:MM:SS[,mmm or .mmm] LEVEL message`, e.g.:

```
2026-12-01 00:01:51,123 INFO Payment authorized for order 1000
```

Levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` (case-insensitive; `WARN` → `WARNING`). Lines that don't match are kept as `UNPARSED` with the raw text as the message — never dropped.

## Known limitations

- One log format only; anything else becomes `UNPARSED`
- Multi-line stack traces become separate `UNPARSED` lines
- Messages differing only by IDs (e.g. order numbers) count separately in "Top repeated problems"
- Results capped at 500 rows per view
- Uses Flask's development server, not a production server

---

Built with Windsurf (now Devin Desktop), using Devin Local with SWE-2 Flash.

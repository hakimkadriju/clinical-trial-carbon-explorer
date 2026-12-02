# TrialGreenifier (Clinical Trial Carbon Explorer project)

## Project and user expectations

Build the FHNW Flask interface for the existing six-table MySQL clinical-trial emissions database. Keep the user informed with concise progress updates and clearly explain any action that needs their approval. Implement authorized work through verification; record remaining work and blockers in `docs/ROADMAP.md`.

The user selected **TrialGreenifier** as the website name. Use this spelling in visible branding. Keep the existing GitHub repository address unless the user requests a repository rename.

## Architecture

- `app.py`: Flask routes, shared filtering and server-rendered Jinja pages.
- `db.py`: request-scoped PyMySQL connections; an independent SQLite demo is supported.
- `seed.py`: deterministic fictional dataset and additive MySQL-script generator.
- `templates/` and `static/style.css`: responsive interface and native bar charts.
- `sql/`: original export, optional sandbox schema, additive seed, verification queries.
- `tests/`: route/data tests and real MySQL 8 integration through GitHub Actions.

## Data and implementation rules

- Preserve the supplied schema and existing records unless a migration is explicitly in scope.
- Never run `sql/original_export.sql` against a populated user database; it drops tables. Integration tests use a unique temporary database only.
- Keep generated records clearly fictional and deterministic. Never invent registered trial IDs, external source URLs, scientific emission factors, or real-world validation.
- Keep SQL values parameterized, escape rendered database text, and retain CSV formula protection.
- Keep filters, chart aggregates and CSV exports consistent. Name searches must include studies without emissions. Detail pages show the full study.
- Keep credentials in ignored environment files; never commit passwords, tokens, private databases or logs.
- The application needs SELECT permissions. Seeding and database administration are separate operations.
- The assignment requires Flask and MySQL; do not replace them with a static mock or a different backend to simplify hosting.

## Development and verification

Use Python 3.12 and a virtual environment. Install `requirements-dev.txt`; run `python -m pytest -q`. Local tests skip the real MySQL integration unless `TEST_MYSQL_HOST` is configured. GitHub Actions supplies MySQL 8 and runs the integration, including original-dump import, repeated-seed idempotency and Flask queries. Never present a skipped integration as a pass.

After changing `seed.py`, regenerate `sql/mock_data_mysql.sql` with `python seed.py` and check that they agree. For interface changes, inspect relevant pages in the supported browser preview when available. Update the README when setup or behavior changes.

## Scope and handoff

Use `docs/ROADMAP.md` for completed features, remaining local setup and optional future improvements. Clearly distinguish code written, tests passed, deployment completed, and changes applied to the user's own database. An AGENTS.md file supplies repository instructions to a coding agent; it does not install or start an autonomous agent.

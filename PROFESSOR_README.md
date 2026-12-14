# neXtrial | FHNW Submission

Flask/MySQL explorer for clinical-trial emissions, with a read-only REST API and browser-rendered SVG charts. All studies and emissions are fictional.

## Run

Requires Python 3.11 or 3.12 and MySQL 8.

1. Import [the demo dump](sql/TrialGreenifier_demo_dump.sql) into a fresh `trialgreenifier_demo` schema.
2. Copy `professor.env.example` to `.env` and set your MySQL connection credentials.
3. Run `python -m pip install -r requirements.txt` and `python -m flask --app app run`.

Open http://127.0.0.1:5000. `GET /health` checks the database connection.

## Dataset and demo check

The snapshot contains **12 studies and 360 emission records**. [Demo emissions CSV](data/demo_emissions.csv) is a joined view with one row per emission record; [relational CSVs and checksums](data/demo_snapshot/) preserve the six source tables.

Filter **ONC-001 → Phase 2 → Patient Travel → 2026**. The result is one emission record, **5,497.92 kg CO₂e**.

Select **API example** next to **About** for a direct link to the filtered study results and a link to the GitHub repository.

```http
GET /api/studies?q=ONC-001&phase=2&category=4&year=2026
GET /api/studies/1
GET /api/emissions?year=2026
```

Run `python -m pytest -q` after installing `requirements-dev.txt`. GitHub Actions runs the MySQL 8 integration checks.

[Source repository](https://github.com/hakimkadriju/clinical-trial-carbon-explorer)

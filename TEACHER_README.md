# neXtrial: teacher reproduction guide

## What this submission contains

This is a Flask/MySQL database explorer for a six-table clinical-trial carbon model. The included database is **fully fictional teaching data**: no real clinical studies, registry records, patient information, measured emissions or verified emission factors were used to generate it.

`sql/TrialGreenifier_demo_dump.sql` contains the entire schema and all rows used by the independent website demo. It is an export from the demo database actually used during development, rather than a new random dataset. It includes primary keys, unique indexes, foreign keys, explicit IDs and INSERT statements. Foreign keys stay enabled and tables/rows are written in dependency order.

The dataset comprises **12 studies, 3 phases, 36 study phases, 5 emission categories, 25 source documents, and 360 emission records**. Total stored emissions: **2,083,203.90 kg CO2e** (approximately 2,083.2 tonnes). The original schema names the quantity `co2_kg`; CO2e is the interpretation used for this exercise.

The files in `data/demo_snapshot/` provide a CSV for each table plus a manifest with row counts, total emissions and SHA-256 hashes. Stored study codes retain the original `MOCK-` prefix to reproduce the exact stored rows. The interface and CSV download display/search the clean codes, e.g. **ONC-001** and **CAR-002**.

This snapshot is the independent 12-study demo, not a dump of Hakim's laptop MySQL instance. The earlier `sql/original_export.sql` contains a separate, smaller ABC1/ABC2/ABC3 exercise dataset; it is not needed for this reproduction and must not be imported over the demo snapshot. The additive `mock_data_mysql.sql` is also unnecessary when using the complete snapshot.

## Reproduce with MySQL (assignment route)

Requirements: Python 3.11 or 3.12, MySQL 8, and a browser. The import account must be able to create a database and its tables; the website account needs SELECT permissions. Use your own local credentials. No credentials or user accounts are embedded in the dump.

1. Extract the supplied application package or download the repository source. Open the folder containing `app.py` and `requirements.txt`.
2. In MySQL Workbench, open **`sql/TrialGreenifier_demo_dump.sql`** and execute it. It creates and selects **`trialgreenifier_demo`**. It deliberately has no DROP statements. Import only into a fresh schema; if that name already exists, stop and choose a different name in its CREATE DATABASE and USE statements and your `.env`. Do not continue past import errors.
3. Open PowerShell in the application folder and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item teacher.env.example .env
```

If Python 3.12 is installed, replace `py -3.11` with `py -3.12`. On macOS/Linux use `python3 -m venv .venv`, `.venv/bin/python`, and `cp teacher.env.example .env` instead.

4. Edit `.env`: set `MYSQL_USER` and `MYSQL_PASSWORD` to your own local MySQL credentials. Adjust host/port if needed. Keep `DB_BACKEND=mysql` and `MYSQL_DATABASE=trialgreenifier_demo` (unless you changed the schema name).
5. Start Flask:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

6. Open **http://127.0.0.1:5000**. http://127.0.0.1:5000/health should return `status: ok` and `backend: mysql`. The public interface omits backend labels; `/health` is the connection check. Leave the terminal running while using the website.

The app does not run the snapshot automatically and does not write to MySQL during browsing. The stored FLOAT type matches the original database and can introduce minor rounding differences after import; individual emissions are specified to two decimal places in the snapshot.

## Verify the imported data

```sql
USE trialgreenifier_demo;
SELECT COUNT(*) AS studies FROM study;                     -- 12
SELECT COUNT(*) AS phases FROM phase;                      -- 3
SELECT COUNT(*) AS study_phases FROM study_phase;           -- 36
SELECT COUNT(*) AS categories FROM emission_category;      -- 5
SELECT COUNT(*) AS source_documents FROM source_document;  -- 25
SELECT COUNT(*) AS emission_records FROM emission_record;  -- 360
SELECT ROUND(SUM(ROUND(co2_kg,2)),2) AS total_kg
FROM emission_record;                                     -- approximately 2083203.90
```

Search **ONC-001** or press its example button, then Go. One study with 30 emission records should appear. Its result total is approximately **110.6 t CO2e**, with a grouped category chart for 2025–2028. Search uses study codes rather than indication names. Category, phase and year filters apply to chart aggregates and CSV exports. Study detail pages show the full study.

## Optional quick preview without MySQL

For the SQL assignment, use the MySQL route above. For a quick independent preview, omit `.env`, or explicitly set `DB_BACKEND=sqlite`, install the requirements and run:

```powershell
$env:DB_BACKEND="sqlite"
.\.venv\Scripts\python.exe -m flask --app app init-demo
.\.venv\Scripts\python.exe -m flask --app app run
```

This reproduces the same fictional dataset using the fixed seed 20261202. Do not run `init-demo` again if the demo already exists. Remove the shell override with `Remove-Item Env:DB_BACKEND` before returning to MySQL mode.

## Scientific limitations

Study names/codes and amounts were generated for software demonstration. The generation formula scales an illustrative baseline by study index, trial phase, category weight and a deterministic pseudo-random factor; it does not model actual trial activity. Source-document names are labels without underlying physical reports. ClinicalTrials.gov links are searches for related research and do not identify these fictional studies as actual registered trials. No scientific carbon-accounting accuracy or representativeness is claimed.

## Source and automated checks

Source: https://github.com/hakimkadriju/clinical-trial-carbon-explorer . If the repository is private, use the supplied ZIP rather than relying on repository access. Python dependencies are listed in `requirements.txt`; no virtual environment, local credentials or runtime database files are shipped.

`requirements-dev.txt` adds pytest. Run `python -m pytest -q`; MySQL integration checks require `TEST_MYSQL_HOST` and create/drop only a uniquely named test database. GitHub Actions supplies MySQL 8 and checks Python 3.11/3.12, including the complete snapshot import.

## REST API and front-end graphics

The optional JSON API offers `GET /api/studies?q=ONC-001`, `GET /api/studies/1`, and `GET /api/emissions?year=2025`. The list endpoint also supports `phase`, `category`, `year`, `limit`, and `offset`. It queries the real database configured in `.env`; it does not serve mock values from JavaScript. Python Flask handles SQL and JSON responses, while browser JavaScript (`static/charts.js`) renders interactive SVG bar charts. Exact grouped-chart values remain available in accessible HTML tables.

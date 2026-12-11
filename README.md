# neXtrial

A Flask interface to the existing MySQL clinical-trial emissions database. Browse studies, search by study code, combine phase/category/year filters, compare emission categories across reporting years, inspect source documents, and export matching emission records as CSV.

**neXtrial — explore the footprint of clinical research.** The website name is neXtrial; the GitHub repository retains its original `clinical-trial-carbon-explorer` address.

Project status and all implementation topics are tracked in [the roadmap](docs/ROADMAP.md). Repository guidance for coding-agent sessions is in [AGENTS.md](AGENTS.md); this file supplies instructions and does not install a background agent.

**For the teacher:** [complete handoff package](submission/TrialGreenifier_teacher_package.zip), [reproduction guide](TEACHER_README.md), [complete MySQL demo dump](sql/TrialGreenifier_demo_dump.sql), and [table-by-table CSV snapshot with manifest](data/demo_snapshot/). The dump recreates the independent 12-study demo. Use this complete dump instead of importing the original export and additive seed. No actual clinical studies were used.

**Do I need Flask to view it?** The machine running this application needs Python and the packages in `requirements.txt`, which include Flask. Install them together using the commands below. A visitor to a hosted version needs only a browser. This repository currently provides a locally runnable app, rather than a public hosted website.

**Already running an earlier copy on Windows?** Follow [the update instructions](docs/updating_windows.md). Preserve `.venv`, `.env` and `instance`; install the updated requirements (Matplotlib is no longer required). The existing demo database remains compatible.

## Study code search and yearly comparison

The two example buttons populate the study-code field without submitting it. Press Go to search; indications such as `Oncology` are not searched. Displayed and exported study codes omit the legacy `MOCK-` prefix: for example, `MOCK-ONC-001` is shown and searched as `ONC-001`. Stored IDs and values are preserved, so existing SQLite/MySQL databases do not need to be rebuilt.

When filters identify one study, the results include a grouped bar chart of emission categories by reporting year. The same chart appears in study details. JavaScript renders it as accessible SVG directly in the browser using SQL aggregates supplied by Flask. Years use consistent dark-to-light green shades, the y-axis starts at zero, and all available reporting years are shown (some demo studies span four years). Expand the values table for exact numbers; a dash means no record was reported for that category/year, rather than a measured zero. Filters apply to chart totals and CSV consistently.

## REST API and JavaScript charts

The website keeps HTML pages for people and has a separate read-only JSON API for software clients.

| Endpoint | Example | Result |
|---|---|---|
| `GET /api/studies` | `/api/studies?q=ONC-001&phase=1&year=2025` | Matching studies and emissions totals |
| `GET /api/studies/<study_id>` | `/api/studies/1` | One study, phases and source-linked emission records |
| `GET /api/emissions` | `/api/emissions?category=1&year=2025` | Totals grouped by category and year |

The same query parameters as the results page apply: `q` is a partial study **code** match, while `phase`, `category` and `year` narrow emissions. `/api/studies` also accepts `limit` (1–100, default 50) and `offset` (0 or greater) for pagination. All amounts are returned in **kg**; the HTML pages display tonnes. Nonexistent study IDs return 404. SQL queries bind user-supplied values rather than concatenating them.

JavaScript in `static/charts.js` creates the charts as accessible SVG directly in the browser from database aggregates embedded in the server-rendered page. Chart values remain in HTML, including the expandable study comparison table. The category and year graphs are not hardcoded and update after applying server-side SQL filters. No chart CDN or third-party account is required. `charts.py` now prepares category/year comparison data; Matplotlib and the former `/charts/studies/<id>.svg` endpoint are no longer used.

## Local address and public domain

`http://127.0.0.1:5000` points to the Flask process on your own computer. You may also use `http://localhost:5000`; the application still needs to be running. A public address containing neXtrial requires a Python-capable hosting service, a hosted database and either a provider subdomain or a registered custom domain with DNS/HTTPS configured. Domain availability has not been checked and no domain has been purchased or public deployment created. Hosting and domain registration are separate from naming the application or GitHub repository.

## Run immediately with the independent demo

Python 3.12 recommended. No MySQL credentials are needed for this first preview.

```powershell
git clone https://github.com/hakimkadriju/clinical-trial-carbon-explorer.git
cd clinical-trial-carbon-explorer
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app init-demo
.\.venv\Scripts\python.exe -m flask --app app run
```

Open **http://127.0.0.1:5000**. These Windows commands do not require activating PowerShell scripts. On macOS/Linux, use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows Python commands.

Without `.env`, the app defaults to a separate SQLite demonstration database in `instance/demo.db`. This is a convenience preview; use MySQL for the assignment. `init-demo` refuses to overwrite an existing demo or operate in MySQL mode. If a `.env` already selects MySQL, temporarily set `DB_BACKEND=sqlite` in the shell to create/run the demo.

## Use your existing MySQL database (assignment)

1. In MySQL Workbench, connect to the server holding `clinical_trial_emissions`.
2. Open `sql/mock_data_mysql.sql`. Select your existing database as the default schema, or execute `USE clinical_trial_emissions;` in that SQL tab before running it.
3. Run the script **once, serially**. It appends fictional `MOCK-…` studies and source documents. It preserves existing data and resolves foreign keys by names/codes, rather than assuming your IDs. Rerunning the complete script does not add duplicate generated records. If Workbench reports an error, stop and roll back the transaction before retrying.
4. Create a local web login using an administrative SQL connection (replace the example password):

```sql
CREATE USER IF NOT EXISTS 'carbon_reader'@'127.0.0.1'
  IDENTIFIED BY 'choose-a-local-password';
GRANT SELECT ON clinical_trial_emissions.* TO 'carbon_reader'@'127.0.0.1';
```

If the account already exists, retain its current password or change it explicitly using `ALTER USER`. MySQL accounts are host-specific: if your server reports `carbon_reader@localhost`, create/grant that local account instead. The website only needs `SELECT`; the importer runs separately under your administrative connection. Your previous ETL roles need not be exported to run this interface.

5. Copy `.env.example` to `.env`. Set the connection host, port, database, username, and actual password. Keep `DB_BACKEND=mysql`.
6. Run `.\.venv\Scripts\python.exe -m flask --app app run` and open http://127.0.0.1:5000. Open `/health` to check the connection; it should return `status: ok` and `backend: mysql`. Backend names are intentionally absent from the public interface.

For a fresh sandbox instead, run `sql/schema_mysql.sql` first, then the mock-data script in that new schema. Set `MYSQL_DATABASE=clinical_trial_explorer_demo` in `.env`. The schema script never drops an existing table, but it should be used only in the new sandbox.

### Expected row counts

| Table | Original export | Generated dataset alone | Existing export + generated data |
|---|---:|---:|---:|
| study | 3 | 12 | 15 |
| phase | 3 | 3 | 3 |
| study_phase | 4 | 36 | 40 |
| emission_category | 5 | 5 | 5 |
| source_document | 6 | 25 | 31 |
| emission_record | 6 | 360 | 366 |

The generated phases/categories reuse the original names. Counts assume the existing database matches the supplied export and has no additional rows. Use `sql/verify_data.sql` to check.

## Alternative: isolated local MySQL stack

With Docker Desktop installed, run `docker compose up --build`. Open http://127.0.0.1:5000. This starts Flask plus MySQL 8 with its own volume and generated dataset. It does not connect to your laptop's existing MySQL. Default credentials in `compose.yaml` are for local teaching use and may be overridden with `DOCKER_MYSQL_ROOT_PASSWORD` and `DOCKER_MYSQL_APP_PASSWORD`. MySQL initialization scripts run only when the volume is first created. `docker compose down` stops the stack and preserves its data.

## Assignment coverage

| Requirement | Implementation |
|---|---|
| Flask | `app.py`, server-rendered Jinja templates |
| Homepage title and purpose | `/`, introductory text and dedicated `/about` page with categories, yearly comparisons and contact details |
| Database entry statistics | Counts of all six tables and portfolio emissions |
| Search field with Go / browse links | Study-code search, two example buttons and `/studies` |
| Results table | `/studies`, filtered SQL aggregates |
| Result graphics | Category/year summary bars and Matplotlib SVG category-by-year comparison for an individual study |
| External database links | ClinicalTrials.gov search from results and study details |
| GitHub | Source, setup documentation and automated checks in this repository |

The original schema has no registry accession or source URL. External links are therefore explicitly labelled **searches for related research**, rather than invented direct trial matches. If your instructor expects a link to the exact original record, add a real registry accession/URL field and populate verified records first.

## Data interpretation

- All generated studies, amounts and source-document names are fictional. `MOCK` prefixes identify the generated records internally; the interface and CSV show study codes without that prefix. A concise data note on `/about` explains the illustrative dataset. Public pages use product language without repeated exercise or backend labels. Data is deterministic (`seed.py` uses a fixed random seed); it is not a scientific benchmark or real trial estimate.
- The original `co2_kg` field is interpreted for this exercise as kg CO₂e. It has no stored impact method, emission-factor metadata or system boundary. No emissions are calculated from activity data.
- A source document supplies the reporting year and emission category. Study-phase dates supply the trial timeline. The generated reporting years fall within their associated phase dates.
- Category/year filters select emission records. Study names/codes identify the associated studies; all filters intersect. Charts, displayed totals and CSV exports share those filters. Detail pages deliberately show the entire study.
- The original `FLOAT` column is preserved. It can introduce small rounding differences; a future migration to `DECIMAL` would improve precision. Totals are summed in kg and displayed in tonnes.
- Existing source documents are database labels; actual PDFs are not part of the export.

## Tests and project layout

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Local tests cover expected sums and filters, zero results, source traceability, special-character search, HTML escaping, CSV totals/formula protection, missing databases, and generated-data integrity. `tests/test_mysql.py` runs only when `TEST_MYSQL_HOST` is set and uses a unique temporary database. It requires a test account able to create/drop that database. GitHub Actions provides MySQL 8 and runs this integration test, including original-export import and repeat-seed verification.

| Path | Purpose |
|---|---|
| `app.py`, `db.py` | Flask routes and parameterized SQL |
| `charts.py` | Grouped Matplotlib SVG bar charts and chart-value matrix |
| `seed.py` | Dataset and reproducible MySQL-script generator |
| `templates/`, `static/` | Responsive interface, charts and styling |
| `sql/mock_data_mysql.sql` | Additive import for the existing schema |
| `sql/schema_mysql.sql` | Optional new MySQL sandbox |
| `sql/original_export.sql` | Unchanged supplied export, retained for reference and tests |
| `docs/export_review.md` | Export inspection and limitations |
| `docs/demo_walkthrough.md` | Suggested presentation sequence |

**Do not rerun `sql/original_export.sql` against your populated database.** It contains `DROP TABLE` statements and recreates the original tables. It is retained as an archive and integration-test input.

The Flask development server is intended for local demonstration. No public production deployment is configured. The optional `package.json` is only a managed-preview launcher after a POSIX `.venv` is installed; Node is not needed to run the application.

The approved neXtrial icon is used in the header and browser tab. Existing database/schema names and teacher-export filenames retain their original names for compatibility. To update through GitHub Desktop, follow [the Windows update guide](docs/updating_windows.md).

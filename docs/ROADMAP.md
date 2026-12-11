# Project topics and task status

This is the project index for **neXtrial**, the FHNW database assignment. The GitHub repository name remains `clinical-trial-carbon-explorer`.

## Assignment implementation — completed

- [x] Inspect the supplied MySQL export: all six tables, primary/foreign keys, indexes and original data.
- [x] Retain an unchanged copy of the export for reference and isolated integration testing.
- [x] Generate deterministic fictional mock data for all tables: 12 studies, 36 study phases, 3 phases, 5 categories, 25 source documents, 360 emission records.
- [x] Supply an additive, serially rerunnable import that preserves existing records and IDs.
- [x] Build the Flask backend with parameterized MySQL queries and a separate SQLite demo.
- [x] Build homepage title, purpose text, database entry statistics and portfolio totals.
- [x] Implement search with a Go button and browse links.
- [x] Implement phase, category and reporting-year filters, result tables and empty states.
- [x] Search study codes only, including studies without emissions; display/export codes without the internal MOCK prefix.
- [x] Add two example buttons that populate the study-code field without auto-submitting.
- [x] Compare one study's emission categories across actual reporting years with JavaScript SVG grouped bars in shades of green; provide an exact-values table and apply the current filters.
- [x] Add category and reporting-year bar charts aligned with the result filters.
- [x] Add study details, phase timelines and emission/source-document traceability.
- [x] Add related-research links to ClinicalTrials.gov without inventing registry matches.
- [x] Add filtered CSV export with spreadsheet formula protection.
- [x] Provide Windows setup, MySQL connection instructions, optional Docker stack and a demonstration walkthrough.
- [x] Save the implementation in the user's GitHub repository.
- [x] Verify browser search, combined filters and source detail pages.
- [x] Run automated route/data checks and real MySQL 8 integration in GitHub Actions; cover code-only search, existing demo compatibility and grouped charts. The workflow checks Python 3.11 and 3.12.
- [x] Add repository instructions for future coding-agent sessions (`AGENTS.md`).
- [x] Export a complete teacher-facing MySQL schema/data snapshot from the actual demo, with six CSV tables, checksums and reproduction instructions.
- [x] Refine public-facing wording, remove exercise/backend banners, and add a dedicated About page with category descriptions, yearly comparisons, one concise mock-data note and Hakim's contact details.

## December API and visualization improvements

- [x] Add JSON endpoints for paginated study search, individual study detail and emissions summaries.
- [x] Expose phase, category, year and code query parameters through the API.
- [x] Replace server-rendered Matplotlib charts with native JavaScript SVG charts while retaining numeric fallback tables.
- [ ] Check updated GitHub Actions tests and verify the new JavaScript rendering in a local browser.
- [ ] Merge the feature branch into main after verification.

## Remaining local setup — requires the user's laptop

- [x] Clone/download the repository on the laptop, install the Python requirements and launch the demo (user confirmed it works).
- [ ] Update that local copy to the latest code and install the added Matplotlib dependency; see `docs/updating_windows.md`.
- [ ] In MySQL Workbench, select `clinical_trial_emissions` and execute `sql/mock_data_mysql.sql`.
- [ ] Run `sql/verify_data.sql`; expected totals for the original export plus generated data are 15 studies, 3 phases, 40 study phases, 5 categories, 31 source documents and 366 emission records.
- [ ] Configure a SELECT-only local web account and ignored `.env` connection settings.
- [ ] Launch Flask locally and verify MySQL connectivity using `/health`.
- [ ] Rehearse the presentation using `docs/demo_walkthrough.md` and the actual MySQL connection.

The cloud development session has no access to the MySQL instance on the user's laptop. Passing the isolated MySQL integration does not mean these local steps have been performed.

## Website branding — completed

- [x] Add the approved flowing X/loop icon to the header and browser tab.
- [x] Select the public-facing name: **neXtrial**, chosen by the user.
- [x] Apply the chosen name consistently to navigation, browser titles, homepage/footer, README and project documentation. Preserve the existing repository URL.

## Optional future topics — outside the current assignment implementation

### Ideas from the CanIsoNet reference review

The [reference review](reference_review_canisonet.md) compares its code and live interface with neXtrial. These are proposed enhancements, not completed work or additional assignment requirements:

- [x] Add clickable example-code buttons based on available study records.
- [ ] Add an in-app Help page covering the data model, filters, units and fictional-data limitations.
- [ ] Add sorting and pagination while keeping chart/CSV totals across all matching records.
- [ ] Consider interactive charts with hover values and image export.
- [ ] Consider source-document metadata pages; actual source-file links require verified URLs/files.

### Longer-term topics

| Topic | Purpose / prerequisite |
|---|---|
| Exact registry links | Add verified registry accessions/URLs; fictional studies cannot be assigned real identifiers. Confirm whether the instructor requires exact original-record links. |
| Scientific methodology | Store system boundaries, impact method, activity data, factors, units and provenance before claiming verified carbon estimates. |
| Schema improvements | Plan DECIMAL precision, non-negative checks, year validation and uniqueness constraints as explicit migrations. |
| Data editing | Define authentication, validation and permissions before adding create/update/delete forms. |
| Public hosting | Choose a Python-capable host and database arrangement. Keep private database credentials server-side. No public deployment exists yet. |
| Standalone coding-agent service | Optional. Current work can be executed through the existing coding session and GitHub connection; AGENTS.md alone does not run background tasks. |

## Approval and progress expectations

Keep progress visible. Continue within authorized scope; ask only for missing information or a consequential decision that requires it. Never ask the user to paste database passwords or API tokens into issues, code, or chat. Record real blockers and distinguish optional improvements from assignment requirements.

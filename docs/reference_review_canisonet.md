# CanIsoNet reference review

Reviewed on 2 December 2026 as a reference for TrialGreenifier's FHNW assignment.

Sources inspected: [repository](https://github.com/KarakulakTulay/CanIsoNet_Web), [live homepage](https://www.caniso.net/), [Help](https://www.caniso.net/help), and the Alzheimer's disease results page. Source inspection covered `app.py`, README, and the shared/home/disease/gene/download templates. This was an implementation and usability review, not a comprehensive security audit. No source code or assets were copied into TrialGreenifier.

## Main conclusion

The core architecture matches our assignment: browser input reaches Flask, parameterized MySQL queries retrieve records, and HTML templates present results and statistics. TrialGreenifier already implements this pattern. CanIsoNet's additional scientific features are useful inspiration rather than evidence that every feature is required for the assignment.

The live site cites a 2023 Bioinformatics Advances publication and describes an isoform-interaction research database. The current site therefore represents a published scientific resource; it should not be treated as a precise measure of the work expected for a single class assignment. Its development history before the published version was not verified.

## What the example does

| Area | Observed implementation | TrialGreenifier comparison |
|---|---|---|
| Backend | Flask routes and MySQL through `flaskext.mysql`; bound values in the inspected search queries | Flask and parameterized PyMySQL queries already implemented |
| Frontend | Jinja templates, Bootstrap, jQuery and Bootstrap Table | Jinja templates and custom responsive CSS already implemented |
| Search | Separate gene/isoform entry points, organism selection, examples and autocomplete | Study name/code search and phase/category/year filters implemented; suggestions and clickable examples are possible additions |
| Browse | Homepage disease table with links into entity-specific pages | Study list and links into full study details implemented |
| Tables | Local table search, column controls and multiple export formats; pagination/sorting configured on some pages | Filtered result tables and CSV implemented; sorting/pagination could improve browsing |
| Charts | Plotly figures, including distributions and top-ten summaries | Category/year bar charts implemented; hover details and image export would add interactivity |
| Entity navigation | Disease, gene, transcript and sample pages link related records | Study page exposes phases and source-document labels; a dedicated source-document page could extend this |
| Scientific context | Help, methodology, FAQs, external database references and publications | About text, data limitations and repository walkthrough implemented; an in-app Help page would improve discoverability |
| Hosting | Public website accessible in a browser | Locally runnable Flask app and development preview; public deployment remains separate work |

## Live behavior verified

- The homepage loaded and showed its search controls and disease browse table.
- Following Alzheimer's Disease opened its results page in another browser tab.
- The results page loaded a Plotly figure and record tables with search, export and column controls.
- Searching the first result table for `DPM1` reduced it to three matching records.

Not every route, export format, chart control or external integration was exercised. Source configuration and live behavior are distinguished above.

## Useful implementation lessons

The most relevant source locations are:

- `app.py`, lines 25–59: fetch homepage data and render the home template.
- `app.py`, lines 62–106: pagination using LIMIT/OFFSET; note the fixed total used there.
- `app.py`, lines 160–200 and 635–703: read query parameters, run joined SQL queries and build result data.
- `app.py`, lines 776–781: a separate endpoint returning Plotly chart JSON.
- `templates/home.html`: autocomplete, clickable examples and disease browse table.
- `templates/Disease_Based.html`: chart rendering, table tools and export configuration.
- `templates/GeneBased.html`: related-record links and embedded interaction network.
- `templates/help.html`: user-facing explanations and research context.

There is no need to adopt pandas, NumPy or a biological interaction graph for our current SQL aggregates. A study-comparison chart would be more relevant to clinical-trial emissions than recreating CanIsoNet's protein network.

## Repository limitations to avoid repeating

`app.py` reads its database configuration from a fixed absolute filesystem path. The inspected repository root does not supply that configuration, a requirements file, or a SQL schema/dump. Thus the published code does not provide a complete independent setup path by itself. Its large application file also combines routing, SQL, data transformations and plotting, and the templates load multiple frontend dependencies from external CDNs. One inspected pagination route uses a fixed total rather than a database count.

TrialGreenifier should retain environment-based configuration, explicit dependencies, reproducible schemas/seeds, shared templates, database-derived totals and automated tests. This is a maintainability assessment, not a claim that the live reference site is unsafe.

## Suggested additions, in priority order

1. **Clickable example searches:** let a visitor open a known mock study immediately. Keep the examples tied to records actually present in the connected database.
2. **In-app Help:** explain the six-table model, filter behavior, reporting years, kg versus tonnes, and the distinction between fictional records and verified footprints.
3. **Sortable tables and pagination:** preserve filters; aggregate charts and CSV across the complete result set rather than only the displayed page.
4. **Interactive charts:** consider hover values and image export while retaining readable tabular values and accessible fallbacks. A dependency such as Plotly should be added only as part of that implementation.
5. **Source-document navigation:** make each source label link to its stored metadata and related emissions. A link to an actual original document needs a real URL/file field.

These additions are recorded as proposed work, not completed features or newly mandatory assignment requirements. The immediate submission prerequisite remains connecting the app to the user's local MySQL instance. Exact external-record links also remain unresolved because the current schema has no real registry accessions or source URLs.

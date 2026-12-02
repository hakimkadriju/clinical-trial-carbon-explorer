# Five-minute assignment demonstration

Website name: **TrialGreenifier**. Purpose: explore the footprint of clinical research.

1. Open the homepage. Introduce the purpose: explore stored clinical-trial emissions and trace their sources. Point out the database statistics, total tonnes and the category/year charts.
2. Search `Oncology` using the Go button. Explain that Flask sends parameterized queries to MySQL, joins the six-table model, and renders the results.
3. Select Phase 2, Patient Travel, and a reporting year present in the data (for the generated oncology study, 2026 or 2027). Run the search and show that table, charts, totals and CSV all use those filters.
4. Open the study name. Show its complete phase timeline and emission records. Explain that category/year are inherited from the source document.
5. Open ClinicalTrials.gov search. Explain that the generated study is fictional, so this is related-research discovery; a future exact linkage needs a real registry accession.
6. Return to the results, reset filters and export CSV. Try a nonexistent study name to demonstrate the empty state.
7. Show the repository, README, mock-data script and test workflow. Explain that the local credentials are in ignored `.env`, while the website account can be read-only.

Before submission: run with `DB_BACKEND=mysql` and confirm the header and `/health`. The independent SQLite preview is for convenience and is not evidence of your local MySQL connection.

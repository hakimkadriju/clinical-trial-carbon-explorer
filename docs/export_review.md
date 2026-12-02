# Review of Dump20261202.sql

Reviewed source: MySQL Workbench export dated 2026-12-02, MySQL 8.0.46, `clinical_trial_emissions`.

The file contains table definitions and INSERT data for all six expected tables. Every table has a primary key. Study code, phase name and category name have unique indexes. All five foreign keys are present: study_phase to study and phase; source_document to emission_category; emission_record to study_phase and source_document. Supporting indexes and AUTO_INCREMENT definitions are present. Character-set, SQL-mode and foreign-key-check settings are saved and restored. The dump ends with its completion marker.

It is structurally sufficient for this six-table application, subject to a successful import. The export alone cannot prove that unrelated objects were not omitted from the original server. No views, routines, triggers, users, grants, CREATE DATABASE or USE statement appear. Select/create the destination schema before importing the archive. Previous ETL roles are server-level setup and are not required in the application export; the web account needs SELECT permission.

Original rows: 3 studies, 3 phases, 4 study phases, 5 categories, 6 source documents, 6 emissions records. Their emission amounts total **9,900 kg**. Foreign-key references resolve to the included rows.

Limitations retained intentionally:

- `co2_kg` is FLOAT, has no non-negative CHECK, and does not encode an impact methodology or unit beyond its name.
- Study phases have no unique constraint on a study/phase/date combination, or CHECK enforcing start <= end. Source-document names are not unique.
- The original data includes a 2025 Transport source linked to a phase beginning in 2025, and several 2026 sources. The supplied relationships do not show an out-of-range reporting year.
- There are no registry identifiers, source URLs, attached source files, or activity/factor records. The interface cannot claim scientific verification or link exact fictional records in a real registry.

The application preserves these definitions. Its additive script identifies its own rows using MOCK-prefixed names/codes, assumes serial execution, and never disables foreign-key checks. It should be run under an account with INSERT and SELECT permission. The web interface performs only SELECT statements.

The original dump contains destructive DROP TABLE statements. The application never executes that dump automatically; integration tests use a uniquely named temporary database.

CREATE TABLE study (study_id INTEGER PRIMARY KEY AUTOINCREMENT, study_code VARCHAR(50) NOT NULL UNIQUE, study_name VARCHAR(100));
CREATE TABLE phase (phase_id INTEGER PRIMARY KEY AUTOINCREMENT, phase_name VARCHAR(50) NOT NULL UNIQUE);
CREATE TABLE emission_category (category_id INTEGER PRIMARY KEY AUTOINCREMENT, category_name VARCHAR(100) NOT NULL UNIQUE);
CREATE TABLE study_phase (study_phase_id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER NOT NULL REFERENCES study(study_id), phase_id INTEGER NOT NULL REFERENCES phase(phase_id), start_year INTEGER, end_year INTEGER);
CREATE TABLE source_document (source_id INTEGER PRIMARY KEY AUTOINCREMENT, category_id INTEGER NOT NULL REFERENCES emission_category(category_id), document_name VARCHAR(100) NOT NULL, reporting_year INTEGER NOT NULL);
CREATE TABLE emission_record (emission_id INTEGER PRIMARY KEY AUTOINCREMENT, study_phase_id INTEGER NOT NULL REFERENCES study_phase(study_phase_id), source_id INTEGER NOT NULL REFERENCES source_document(source_id), co2_kg FLOAT NOT NULL);

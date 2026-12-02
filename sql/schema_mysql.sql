-- Optional NEW sandbox only. This does not select or replace your existing schema.
CREATE DATABASE IF NOT EXISTS clinical_trial_explorer_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE clinical_trial_explorer_demo;
CREATE TABLE IF NOT EXISTS study (study_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, study_code VARCHAR(50) NOT NULL UNIQUE, study_name VARCHAR(100));
CREATE TABLE IF NOT EXISTS phase (phase_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, phase_name VARCHAR(50) NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS emission_category (category_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, category_name VARCHAR(100) NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS study_phase (study_phase_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, study_id INT NOT NULL, phase_id INT NOT NULL, start_year INT, end_year INT, FOREIGN KEY(study_id) REFERENCES study(study_id), FOREIGN KEY(phase_id) REFERENCES phase(phase_id));
CREATE TABLE IF NOT EXISTS source_document (source_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, category_id INT NOT NULL, document_name VARCHAR(100) NOT NULL, reporting_year INT NOT NULL, FOREIGN KEY(category_id) REFERENCES emission_category(category_id));
CREATE TABLE IF NOT EXISTS emission_record (emission_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, study_phase_id INT NOT NULL, source_id INT NOT NULL, co2_kg FLOAT NOT NULL, FOREIGN KEY(study_phase_id) REFERENCES study_phase(study_phase_id), FOREIGN KEY(source_id) REFERENCES source_document(source_id));

-- Run in your selected MySQL schema after the mock import.
SELECT 'study' AS table_name, COUNT(*) AS entries FROM study
UNION ALL SELECT 'phase',COUNT(*) FROM phase
UNION ALL SELECT 'study_phase',COUNT(*) FROM study_phase
UNION ALL SELECT 'emission_category',COUNT(*) FROM emission_category
UNION ALL SELECT 'source_document',COUNT(*) FROM source_document
UNION ALL SELECT 'emission_record',COUNT(*) FROM emission_record;

-- Should return no rows for supplied and generated datasets.
SELECT er.emission_id FROM emission_record er
LEFT JOIN study_phase sp ON sp.study_phase_id=er.study_phase_id
LEFT JOIN source_document sd ON sd.source_id=er.source_id
WHERE sp.study_phase_id IS NULL OR sd.source_id IS NULL OR er.co2_kg<0;

-- Reporting-year consistency (also expected empty for this dataset).
SELECT er.emission_id,sd.reporting_year,sp.start_year,sp.end_year
FROM emission_record er
JOIN study_phase sp ON sp.study_phase_id=er.study_phase_id
JOIN source_document sd ON sd.source_id=er.source_id
WHERE sd.reporting_year<sp.start_year OR sd.reporting_year>sp.end_year;

"""Deterministic fictional data and additive MySQL seed generation."""
import random
import sqlite3
from pathlib import Path

CATEGORIES = ['Transport', 'Drug Manufacturing', 'Monitoring', 'Patient Travel', 'Sample Logistics']
STUDIES = [
    ('MOCK-ONC-001', 'Aurora Oncology'), ('MOCK-CAR-002', 'Pulse Cardiology'),
    ('MOCK-DIA-003', 'Glucose Diabetes'), ('MOCK-IMM-004', 'Compass Immunology'),
    ('MOCK-NEU-005', 'Horizon Neurology'), ('MOCK-RES-006', 'Breathe Respiratory'),
    ('MOCK-DER-007', 'Clarity Dermatology'), ('MOCK-INF-008', 'Shield Infectious Disease'),
    ('MOCK-REN-009', 'Stream Renal Health'), ('MOCK-HEM-010', 'Beacon Hematology'),
    ('MOCK-OPH-011', 'Focus Ophthalmology'), ('MOCK-RHE-012', 'Motion Rheumatology'),
]


def dataset():
    rng = random.Random(20261202)
    data = {name: [] for name in ['study', 'phase', 'study_phase', 'emission_category', 'source_document', 'emission_record']}
    data['study'] = [(i, *study) for i, study in enumerate(STUDIES, 1)]
    data['phase'] = [(i, f'Phase {i}') for i in range(1, 4)]
    data['emission_category'] = list(enumerate(CATEGORIES, 1))
    for year in range(2024, 2029):
        for category_id, name in enumerate(CATEGORIES, 1):
            data['source_document'].append((len(data['source_document'])+1, category_id, f'MOCK_{name.replace(" ", "_")}_{year}', year))
    for study_id in range(1, 13):
        for phase_id in range(1, 4):
            start = 2024 + (study_id % 2) + phase_id - 1
            sp_id = len(data['study_phase']) + 1
            data['study_phase'].append((sp_id, study_id, phase_id, start, start+1))
            for year in (start, start+1):
                for category_id, weight in enumerate([0.18, 0.27, 0.12, 0.31, 0.12], 1):
                    amount = round((study_id*1700 + phase_id*9000) * weight * rng.uniform(0.7, 1.3), 2)
                    source_id = (year-2024)*5 + category_id
                    data['emission_record'].append((len(data['emission_record'])+1, sp_id, source_id, amount))
    return data


def init_sqlite(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript((Path(__file__).parent/'sql/schema_sqlite.sql').read_text())
        for table, rows in dataset().items():
            placeholders = ','.join('?' for _ in rows[0])
            db.executemany(f'INSERT INTO {table} VALUES ({placeholders})', rows)


def sql_literal(value):
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + value.replace("'", "''") + "'"


def mysql_seed():
    data = dataset()
    statements = [
        '-- FICTIONAL teaching data. Select the target schema before running.',
        '-- Additive; run serially. Rerunning does not duplicate this dataset.',
        '-- Existing rows and IDs are preserved. No emission factors are implied.',
        'START TRANSACTION;',
    ]
    def add(table, columns, values, predicate):
        statements.append(f'INSERT INTO {table} ({columns}) SELECT {values} WHERE NOT EXISTS (SELECT 1 FROM {table} WHERE {predicate});')
    for _, code, name in data['study']:
        add('study', 'study_code,study_name', f'{sql_literal(code)},{sql_literal(name)}', f'study_code={sql_literal(code)}')
    for _, name in data['phase']:
        add('phase', 'phase_name', sql_literal(name), f'phase_name={sql_literal(name)}')
    for _, name in data['emission_category']:
        add('emission_category', 'category_name', sql_literal(name), f'category_name={sql_literal(name)}')
    def study(i):
        return f'(SELECT study_id FROM study WHERE study_code={sql_literal(STUDIES[i-1][0])})'
    def phase(i):
        return f"(SELECT phase_id FROM phase WHERE phase_name='Phase {i}')"
    for _, study_id, phase_id, start, end in data['study_phase']:
        predicate = f'study_id={study(study_id)} AND phase_id={phase(phase_id)} AND start_year={start} AND end_year={end}'
        add('study_phase', 'study_id,phase_id,start_year,end_year', f'{study(study_id)},{phase(phase_id)},{start},{end}', predicate)
    for _, category_id, name, year in data['source_document']:
        cat = f'(SELECT category_id FROM emission_category WHERE category_name={sql_literal(CATEGORIES[category_id-1])})'
        add('source_document', 'category_id,document_name,reporting_year', f'{cat},{sql_literal(name)},{year}', f'document_name={sql_literal(name)} AND category_id={cat} AND reporting_year={year}')
    for _, sp_id, source_id, amount in data['emission_record']:
        _, study_id, phase_id, start, end = data['study_phase'][sp_id-1]
        _, category_id, name, year = data['source_document'][source_id-1]
        sp = f'(SELECT study_phase_id FROM study_phase WHERE study_id={study(study_id)} AND phase_id={phase(phase_id)} AND start_year={start} AND end_year={end} ORDER BY study_phase_id LIMIT 1)'
        source = f'(SELECT source_id FROM source_document WHERE document_name={sql_literal(name)} AND reporting_year={year} AND category_id=(SELECT category_id FROM emission_category WHERE category_name={sql_literal(CATEGORIES[category_id-1])}) ORDER BY source_id LIMIT 1)'
        add('emission_record', 'study_phase_id,source_id,co2_kg', f'{sp},{source},{amount}', f'study_phase_id={sp} AND source_id={source}')
    statements.append('COMMIT;')
    return '\n'.join(statements) + '\n'


if __name__ == '__main__':
    (Path(__file__).parent/'sql/mock_data_mysql.sql').write_text(mysql_seed(), encoding='utf-8')

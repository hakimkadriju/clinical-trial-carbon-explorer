"""Export the existing SQLite demo as a complete MySQL schema/data snapshot.

This reads the database already used by the demo. It never generates new rows,
modifies that database, connects to MySQL or reads credentials.
"""
import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
TABLES = ['study', 'phase', 'emission_category', 'study_phase', 'source_document', 'emission_record']


def snapshot(database):
    path = Path(database).resolve()
    with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as connection:
        connection.execute('BEGIN')
        if connection.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Foreign-key integrity check failed')
        data = {}
        for table in TABLES:
            cursor = connection.execute(f'SELECT * FROM {table} ORDER BY 1')
            data[table] = {'columns':[item[0] for item in cursor.description], 'rows':cursor.fetchall()}
        return data


def literal(value):
    if value is None:
        return 'NULL'
    if isinstance(value,(int,float)):
        return str(value)
    # Strings in this frozen teaching dataset contain no SQL-mode-sensitive text.
    if '\\' in value or '\x00' in value:
        raise ValueError('Unexpected SQL-mode-sensitive character in demo text')
    return "'"+value.replace("'","''")+"'"


def build_dump(data, schema='trialgreenifier_demo'):
    if not re.fullmatch('[A-Za-z_][A-Za-z0-9_]{0,63}',schema):
        raise ValueError('Invalid MySQL schema name')
    original = (ROOT/'sql/original_export.sql').read_text(encoding='utf-8')
    lines = [
        '-- TrialGreenifier: complete fictional demo snapshot for MySQL 8.',
        '-- Exported from the actual SQLite demo, not from a live clinical database.',
        '-- Contains schema, keys, explicit IDs and every stored row.',
        '-- ALL study identities, source labels and emission values are illustrative.',
        '-- Stored MOCK- prefixes are hidden by the website and CSV interface.',
        '-- Import into a NEW schema. This script never drops or replaces a database.',
        '-- If this schema exists, stop and choose another name in CREATE DATABASE / USE.',
        'SET NAMES utf8mb4;',
        f'CREATE DATABASE `{schema}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;',
        f'USE `{schema}`;',
        '',
    ]
    for table in TABLES:
        match = re.search(r'CREATE TABLE `'+table+r'` \(.*?\) ENGINE=InnoDB[^;]*;',original,re.S)
        if not match:
            raise ValueError(f'Missing original definition: {table}')
        definition = re.sub(r' AUTO_INCREMENT=\d+', '', match.group(0))
        lines.extend([f'-- Table: {table}', definition, ''])
    lines.append('START TRANSACTION;')
    for table in TABLES:
        contents = data[table]
        lines.append(f'-- {table}: {len(contents["rows"])} rows')
        if contents['rows']:
            columns = ','.join(f'`{name}`' for name in contents['columns'])
            values = ',\n'.join('('+','.join(literal(value) for value in row)+')' for row in contents['rows'])
            lines.append(f'INSERT INTO `{table}` ({columns}) VALUES\n{values};')
        lines.append('')
    lines.extend(['COMMIT;', '-- End of complete snapshot.', ''])
    return '\n'.join(lines)


def write_export(database, output, csv_directory):
    data = snapshot(database)
    output, csv_directory = Path(output), Path(csv_directory)
    output.parent.mkdir(parents=True,exist_ok=True)
    csv_directory.mkdir(parents=True,exist_ok=True)
    output.write_text(build_dump(data),encoding='utf-8',newline='\n')
    hashes = {}
    for table, contents in data.items():
        path = csv_directory/f'{table}.csv'
        with path.open('w',encoding='utf-8',newline='') as file:
            writer = csv.writer(file,lineterminator='\n')
            writer.writerow(contents['columns'])
            writer.writerows(contents['rows'])
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    amounts = data['emission_record']
    index = amounts['columns'].index('co2_kg')
    total = sum(Decimal(str(row[index])) for row in amounts['rows'])
    manifest = {
        'project':'TrialGreenifier',
        'dataset_kind':'Fully fictional teaching data; not actual registered trials',
        'source':'Snapshot of the existing application SQLite demo database',
        'generator':'seed.py dataset(), fixed random seed 20261202',
        'mysql_schema':'trialgreenifier_demo',
        'row_counts':{table:len(value['rows']) for table,value in data.items()},
        'total_co2_kg':str(total.quantize(Decimal('0.01'))),
        'display_unit':'Stored co2_kg interpreted as kg CO2e for the exercise',
        'stored_study_code_example':'MOCK-ONC-001',
        'displayed_study_code_example':'ONC-001',
        'sql_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
        'csv_sha256':hashes,
        'notes':[
            'The original six-row ABC1/ABC2/ABC3 dataset is not part of the independent 12-study demo.',
            'Source-document names are labels; no physical source PDFs or clinical records exist for these generated data.',
            'The FLOAT type is preserved from the original schema; MySQL storage may introduce small binary rounding differences.',
            'A fresh MySQL import recreates the same records, IDs and relationships as this demo.',
        ],
    }
    (csv_directory/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return manifest


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database',type=Path,default=ROOT/'instance/demo.db')
    parser.add_argument('--output',type=Path,default=ROOT/'sql/TrialGreenifier_demo_dump.sql')
    parser.add_argument('--csv-directory',type=Path,default=ROOT/'data/demo_snapshot')
    args = parser.parse_args()
    print(json.dumps(write_export(args.database,args.output,args.csv_directory),indent=2))

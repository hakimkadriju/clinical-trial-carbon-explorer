import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from scripts.export_demo import TABLES, build_dump, snapshot
from seed import init_sqlite

ROOT = Path(__file__).resolve().parents[1]


def test_snapshot_is_the_exact_demo_and_csv_manifest_matches(tmp_path):
    database = tmp_path/'demo.db'
    init_sqlite(database)
    data = snapshot(database)
    dump = ROOT/'sql/TrialGreenifier_demo_dump.sql'
    assert build_dump(data) == dump.read_text(encoding='utf-8')
    assert 'DROP TABLE' not in dump.read_text() and 'DROP DATABASE' not in dump.read_text()
    manifest = json.loads((ROOT/'data/demo_snapshot/manifest.json').read_text())
    assert hashlib.sha256(dump.read_bytes()).hexdigest() == manifest['sql_sha256']
    for table in TABLES:
        path = ROOT/f'data/demo_snapshot/{table}.csv'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['csv_sha256'][path.name]
        with path.open(newline='',encoding='utf-8') as file:
            rows = list(csv.reader(file))
        assert rows[0] == data[table]['columns']
        assert rows[1:] == [[str(value) for value in row] for row in data[table]['rows']]
        assert len(rows)-1 == manifest['row_counts'][table]
    total = sum(Decimal(str(row[3])) for row in data['emission_record']['rows'])
    assert total == Decimal(manifest['total_co2_kg']) == Decimal('2083203.90')

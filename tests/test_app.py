import csv
import io
import sqlite3

import pytest

from app import create_app
from seed import init_sqlite


@pytest.fixture
def client(tmp_path):
    path = tmp_path/'test.db'
    with sqlite3.connect(path) as db:
        from pathlib import Path
        db.executescript((Path(__file__).parents[1]/'sql/schema_sqlite.sql').read_text())
        db.executescript('''
            INSERT INTO study VALUES (1,'ONC-1','Oncology'),(2,'CAR-2','Cardiology'),(3,'EMPTY','No records');
            INSERT INTO phase VALUES (1,'Phase 1'),(2,'Phase 2');
            INSERT INTO emission_category VALUES (1,'Transport'),(2,'Drug Manufacturing');
            INSERT INTO study_phase VALUES (1,1,1,2025,2026),(2,1,2,2026,2027),(3,2,1,2025,2026);
            INSERT INTO source_document VALUES (1,1,'Shipping',2025),(2,2,'Manufacturing',2026);
            INSERT INTO emission_record VALUES (1,1,1,1000),(2,2,2,2000),(3,3,1,500);
        ''')
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(path)})
    return app.test_client()


def test_overview_and_browse_include_empty_studies(client):
    page = client.get('/')
    assert page.status_code == 200
    assert b'3.5' in page.data and b'No records' in page.data
    page = client.get('/studies')
    assert b'3 studies found' in page.data
    assert b'No records' in page.data
    page = client.get('/studies?q=No+records')
    assert b'1 study found' in page.data
    assert b'0.0 t CO' in page.data


def test_combined_filters_and_chart_totals(client):
    page = client.get('/studies?q=Oncology&phase=1&category=1&year=2025')
    assert page.status_code == 200
    assert b'1 study found' in page.data
    assert b'1.0 t CO' in page.data
    assert b'Cardiology' not in page.data
    rows = list(csv.DictReader(io.StringIO(client.get('/export.csv?q=Oncology&phase=1&category=1&year=2025').text)))
    assert len(rows) == 1
    assert float(rows[0]['co2_kg']) == 1000
    assert rows[0]['study_code'] == 'ONC-1'


def test_search_and_special_characters_are_safe(client):
    for term in ["' OR 1=1 --", '%', '_', '<script>alert(1)</script>']:
        page = client.get('/studies', query_string={'q':term})
        assert page.status_code == 200
        assert b'0 studies found' in page.data
        assert b'<script>alert(1)</script>' not in page.data


@pytest.mark.parametrize('url', ['/studies?phase=abc','/studies?year=-1','/studies?category=99999','/studies?q='+'x'*101])
def test_invalid_filters(client, url):
    assert client.get(url).status_code == 400


def test_detail_sources_external_links_and_missing_study(client):
    page = client.get('/studies/1')
    assert page.status_code == 200
    assert b'Shipping' in page.data and b'Manufacturing' in page.data
    assert b'https://clinicaltrials.gov/search?term=Oncology' in page.data
    assert b'3.0 t CO' in page.data
    assert client.get('/studies/999').status_code == 404
    assert client.get('/studies/3').status_code == 200


def test_export_all_and_empty(client):
    response = client.get('/export.csv')
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == 3
    assert sum(float(row['co2_kg']) for row in rows) == 3500
    assert response.headers['Content-Disposition'].startswith('attachment;')
    assert len(list(csv.DictReader(io.StringIO(client.get('/export.csv?q=unknown').text)))) == 0


def test_unavailable_database_does_not_leak_credentials(tmp_path):
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(tmp_path/'missing.db')})
    response = app.test_client().get('/')
    assert response.status_code == 503
    assert b'Database unavailable' in response.data
    assert not (tmp_path/'missing.db').exists()


def test_generated_dataset_integrity_and_demo_command(tmp_path):
    path = tmp_path/'demo.db'
    init_sqlite(path)
    with sqlite3.connect(path) as db:
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        assert db.execute('SELECT COUNT(*) FROM emission_record').fetchone()[0] == 360
        assert db.execute('SELECT COUNT(*) FROM study_phase').fetchone()[0] == 36
        assert db.execute('''SELECT COUNT(*) FROM emission_record er
            JOIN study_phase sp USING(study_phase_id) JOIN source_document sd USING(source_id)
            WHERE sd.reporting_year < sp.start_year OR sd.reporting_year > sp.end_year OR er.co2_kg<0''').fetchone()[0] == 0
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(path)})
    assert app.test_cli_runner().invoke(args=['init-demo']).exit_code != 0
    assert app.test_client().get('/health').json == {'status':'ok','backend':'sqlite'}


def test_csv_formula_protection(tmp_path):
    path = tmp_path/'formula.db'
    init_sqlite(path)
    with sqlite3.connect(path) as db:
        db.execute("UPDATE study SET study_name='=HYPERLINK(1)' WHERE study_id=1")
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(path)})
    rows = list(csv.DictReader(io.StringIO(app.test_client().get('/export.csv').text)))
    assert [r for r in rows if r['study_code']=='MOCK-ONC-001'][0]['study_name'].startswith("'=")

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
    page = client.get('/studies?q=EMPTY')
    assert b'1 study found' in page.data
    assert b'0.0 t CO' in page.data


def test_combined_filters_and_chart_totals(client):
    page = client.get('/studies?q=ONC-1&phase=1&category=1&year=2025')
    assert page.status_code == 200
    assert b'1 study found' in page.data
    assert b'1.0 t CO' in page.data
    assert b'Cardiology' not in page.data
    rows = list(csv.DictReader(io.StringIO(client.get('/export.csv?q=ONC-1&phase=1&category=1&year=2025').text)))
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
    assert b'Study data unavailable' in response.data
    assert not (tmp_path/'missing.db').exists()


def test_about_explains_the_explorer_and_shows_contact_details(client):
    response = client.get('/about')
    assert response.status_code == 200
    page = response.text
    for category in ['Transport','Drug Manufacturing','Monitoring','Patient Travel','Sample Logistics']:
        assert category in page
    assert 'Hakim Kadriju' in page
    assert 'Master in Environmental Technologies' in page
    assert 'mailto:hakim.kadriju@students.fhnw.ch' in page
    assert page.count('mock data') == 1
    assert 'rather than represent measured clinical trial emissions' in page
    assert 'reporting years' in page
    assert 'href="/about" aria-current="page"' in page


def test_about_and_contact_still_work_when_database_is_unavailable(tmp_path):
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(tmp_path/'missing.db')})
    client = app.test_client()
    assert client.get('/about').status_code == 200
    error = client.get('/')
    assert error.status_code == 503
    assert b'flask --app' not in error.data
    assert b'/about#contact' in error.data


@pytest.mark.parametrize('url',['/','/studies','/studies/1'])
def test_public_pages_use_product_wording_without_repeated_disclaimers(client,url):
    response = client.get(url)
    assert response.status_code == 200
    page = response.text
    for wording in ['Teaching','teaching application','prototype','SQLite demo','Independent demo','FICTIONAL STUDY','mock data','Database application','co2_kg']:
        assert wording not in page
    assert 'href="/about"' in page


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
    assert [r for r in rows if r['study_code']=='ONC-001'][0]['study_name'].startswith("'=")


def test_search_uses_codes_only_and_buttons_use_available_codes(client):
    assert b'0 studies found' in client.get('/studies?q=Oncology').data
    assert b'1 study found' in client.get('/studies?q=ONC-1').data
    assert len(list(csv.DictReader(io.StringIO(client.get('/export.csv?q=Oncology').text)))) == 0
    for url in ['/', '/studies']:
        page = client.get(url).text
        assert page.count('data-example-code=') == 2
        assert 'data-example-code="ONC-1"' in page
        assert 'data-example-code="CAR-2"' in page


def test_legacy_mock_codes_are_clean_in_search_display_and_export(tmp_path):
    path = tmp_path/'legacy.db'
    init_sqlite(path)
    app = create_app({'TESTING':True,'DB_BACKEND':'sqlite','SQLITE_PATH':str(path)})
    client = app.test_client()
    page = client.get('/studies?q=ONC-001')
    assert b'1 study found' in page.data
    assert b'MOCK-ONC-001' not in page.data
    assert b'MOCK-ONC-001' not in client.get('/studies/1').data
    assert b'MOCK-' not in client.get('/').data
    rows = list(csv.DictReader(io.StringIO(client.get('/export.csv?q=ONC-001').text)))
    assert len(rows) == 30
    assert {row['study_code'] for row in rows} == {'ONC-001'}
    with sqlite3.connect(path) as db:
        # The web application must not rewrite the user's stored data.
        assert db.execute('SELECT study_code FROM study WHERE study_id=1').fetchone()[0] == 'MOCK-ONC-001'


def test_grouped_chart_values_missing_records_and_stable_year_colors(client):
    from charts import comparison_data
    data = comparison_data([
        {'category':'Transport', 'year':2025, 'kg':1000},
        {'category':'Drug Manufacturing', 'year':2026, 'kg':2000},
    ], [2025,2026])
    assert data['categories'] == [
        {'name':'Drug Manufacturing', 'values':[None,2000]},
        {'name':'Transport', 'values':[1000,None]},
    ]
    narrowed = comparison_data([{'category':'Drug Manufacturing','year':2026,'kg':2000}], [2025,2026])
    assert narrowed['years'][0]['color'] == data['years'][1]['color']
    page = client.get('/studies?q=ONC-1').text
    assert 'categories across years' in page
    assert '1.000' in page and '2.000' in page
    assert 'View chart values' in page
    assert 'comparison-chart' not in client.get('/studies').text


def test_rest_list_filters_pagination_and_validation(client):
    response = client.get('/api/studies')
    assert response.status_code == 200 and response.mimetype == 'application/json'
    assert response.json['pagination'] == {'limit': 50, 'offset': 0, 'total': 3}
    assert len(response.json['data']) == 3
    assert client.get('/api/studies?q=ONC-1').json['data'][0]['total_co2_kg'] == 3000
    narrowed = client.get('/api/studies?q=ONC-1&phase=1&category=1&year=2025').json
    assert narrowed['pagination']['total'] == 1
    assert narrowed['data'][0]['total_co2_kg'] == 1000
    assert client.get('/api/studies?limit=1&offset=1').json['data'][0]['study_code'] == 'CAR-2'
    assert client.get('/api/studies?q=Oncology').json['pagination']['total'] == 0
    for url in ['/api/studies?limit=0','/api/studies?limit=101',
                '/api/studies?offset=-1','/api/studies?phase=abc']:
        assert client.get(url).status_code == 400


def test_rest_detail_emissions_and_404(client):
    response = client.get('/api/studies/1')
    assert response.status_code == 200 and response.mimetype == 'application/json'
    assert response.json['study_code'] == 'ONC-1'
    assert response.json['total_co2_kg'] == 3000
    assert len(response.json['emissions']) == 2
    assert response.json['phases'][0]['start_year'] == 2025
    missing = client.get('/api/studies/999')
    assert missing.status_code == 404 and missing.json['error'] == 'Study not found'


def test_rest_emission_summary_and_browser_charts(client):
    summary = client.get('/api/emissions?phase=1&year=2025')
    assert summary.status_code == 200
    assert summary.json['total_co2_kg'] == 1500
    assert summary.json['record_count'] == 2
    assert summary.json['by_year'][0]['year'] == 2025
    page = client.get('/studies?q=ONC-1')
    assert b'data-chart="grouped"' in page.data
    assert b'charts.js' in page.data
    assert b'View chart values' in page.data
    assert b'/charts/studies/1.svg' not in page.data
    assert b'data-chart="horizontal"' in client.get('/').data

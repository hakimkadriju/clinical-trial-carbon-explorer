"""neXtrial — Flask interface to the six-table clinical trial SQL model."""
import csv
import io
import os
import sqlite3
from pathlib import Path
from urllib.parse import urlencode

import click
import pymysql
from dotenv import load_dotenv
from flask import Flask, Response, abort, jsonify, render_template, request

from db import close_db, query
from charts import comparison_data
from seed import init_sqlite

ROOT = Path(__file__).resolve().parent
DISPLAY_CODE_SQL = "CASE WHEN SUBSTR(s.study_code,1,5)='MOCK-' THEN SUBSTR(s.study_code,6) ELSE s.study_code END"
JOINS = '''FROM emission_record er
JOIN study_phase sp ON sp.study_phase_id=er.study_phase_id
JOIN study s ON s.study_id=sp.study_id
JOIN phase p ON p.phase_id=sp.phase_id
JOIN source_document sd ON sd.source_id=er.source_id
JOIN emission_category ec ON ec.category_id=sd.category_id'''


def create_app(test_config=None):
    load_dotenv(ROOT / '.env')
    app = Flask(__name__)
    app.config.from_mapping(
        DB_BACKEND=os.getenv('DB_BACKEND', 'sqlite'),
        SQLITE_PATH=os.getenv('SQLITE_PATH', str(ROOT/'instance/demo.db')),
        MYSQL_HOST=os.getenv('MYSQL_HOST', '127.0.0.1'),
        MYSQL_PORT=int(os.getenv('MYSQL_PORT', '3306')),
        MYSQL_DATABASE=os.getenv('MYSQL_DATABASE', 'clinical_trial_emissions'),
        MYSQL_USER=os.getenv('MYSQL_USER', 'carbon_reader'),
        MYSQL_PASSWORD=os.getenv('MYSQL_PASSWORD', ''),
    )
    if test_config:
        app.config.update(test_config)
    if app.config['DB_BACKEND'] not in ('sqlite', 'mysql'):
        raise ValueError('DB_BACKEND must be mysql or sqlite')
    app.teardown_appcontext(close_db)
    app.jinja_env.filters['number'] = lambda n: f'{float(n or 0):,.0f}'
    app.jinja_env.filters['tonnes'] = lambda n: f'{float(n or 0)/1000:,.1f}'
    app.jinja_env.filters['registry_url'] = lambda name: 'https://clinicaltrials.gov/search?' + urlencode({'term': name})
    app.jinja_env.filters['study_code'] = lambda code: code.removeprefix('MOCK-')
    app.jinja_env.filters['source_label'] = lambda name: name.removeprefix('MOCK_')

    @app.context_processor
    def context():
        return {'backend': app.config['DB_BACKEND']}

    def filters():
        q = request.args.get('q', '').strip()
        if len(q) > 100:
            abort(400, 'Search must be 100 characters or fewer.')
        values = {'q': q}
        for key in ('phase', 'category', 'year'):
            raw = request.args.get(key, '')
            if raw and (not raw.isascii() or not raw.isdigit() or len(raw)>4 or int(raw)<1):
                abort(400, f'Invalid {key} filter.')
            values[key] = int(raw) if raw else ''
        return values

    def where_for(values, detail_id=None):
        clauses, params = [], []
        if detail_id is not None:
            clauses.append('s.study_id=?')
            params.append(detail_id)
        if values['q']:
            # Treat wildcard characters literally using a portable ESCAPE clause.
            term = '%' + values['q'].replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'
            clauses.append(f"({DISPLAY_CODE_SQL} LIKE ? ESCAPE '!')")
            params.append(term)
        for key, column in [('phase', 'p.phase_id'), ('category', 'ec.category_id'), ('year', 'sd.reporting_year')]:
            if values[key] != '':
                clauses.append(f'{column}=?')
                params.append(values[key])
        return (' WHERE ' + ' AND '.join(clauses) if clauses else ''), params

    def aggregates(values, detail_id=None):
        where, params = where_for(values, detail_id)
        totals = query('SELECT COUNT(*) AS records, COUNT(DISTINCT s.study_id) AS studies, COALESCE(SUM(er.co2_kg),0) AS kg ' + JOINS + where, params)[0]
        categories = query('SELECT ec.category_name AS label, SUM(er.co2_kg) AS kg ' + JOINS + where + ' GROUP BY ec.category_id,ec.category_name ORDER BY kg DESC', params)
        years = query('SELECT sd.reporting_year AS label, SUM(er.co2_kg) AS kg ' + JOINS + where + ' GROUP BY sd.reporting_year ORDER BY sd.reporting_year', params)
        return totals, categories, years

    def example_codes():
        rows = query('SELECT study_code FROM study ORDER BY study_id LIMIT 2')
        return [row['study_code'].removeprefix('MOCK-') for row in rows]

    def grouped_categories(values, study_id):
        where, params = where_for(values, study_id)
        rows = query('SELECT ec.category_name AS category,sd.reporting_year AS year,SUM(er.co2_kg) AS kg ' + JOINS + where + ' GROUP BY ec.category_id,ec.category_name,sd.reporting_year ORDER BY ec.category_name,sd.reporting_year', params)
        available_years = [row['reporting_year'] for row in query('SELECT DISTINCT reporting_year FROM source_document ORDER BY reporting_year')]
        return comparison_data(rows, available_years)

    @app.get('/about')
    def about():
        return render_template('about.html')

    @app.get('/')
    def home():
        counts = {}
        for table in ['study', 'phase', 'study_phase', 'emission_category', 'source_document', 'emission_record']:
            counts[table] = query(f'SELECT COUNT(*) AS n FROM {table}')[0]['n']
        totals, categories, years = aggregates({'q':'', 'phase':'', 'category':'', 'year':''})
        studies = query('''SELECT s.study_id,s.study_code,s.study_name,COUNT(er.emission_id) AS records,COALESCE(SUM(er.co2_kg),0) AS kg
            FROM study s LEFT JOIN study_phase sp ON sp.study_id=s.study_id
            LEFT JOIN emission_record er ON er.study_phase_id=sp.study_phase_id
            GROUP BY s.study_id,s.study_code,s.study_name ORDER BY kg DESC LIMIT 5''')
        return render_template('home.html', counts=counts, totals=totals, categories=categories, years=years, studies=studies, example_codes=example_codes())

    @app.get('/studies')
    def studies():
        values = filters()
        where, params = where_for(values)
        # Start from study so code searches also find studies with no emissions.
        rows = query('''SELECT s.study_id,s.study_code,s.study_name,COUNT(DISTINCT sp.phase_id) AS phases,COUNT(er.emission_id) AS records,COALESCE(SUM(er.co2_kg),0) AS kg
            FROM study s LEFT JOIN study_phase sp ON sp.study_id=s.study_id
            LEFT JOIN phase p ON p.phase_id=sp.phase_id
            LEFT JOIN emission_record er ON er.study_phase_id=sp.study_phase_id
            LEFT JOIN source_document sd ON sd.source_id=er.source_id
            LEFT JOIN emission_category ec ON ec.category_id=sd.category_id
            ''' + where + ' GROUP BY s.study_id,s.study_code,s.study_name ORDER BY kg DESC', params)
        totals, categories, years = aggregates(values)
        comparison = grouped_categories(values, rows[0]['study_id']) if len(rows)==1 else None
        return render_template('studies.html', values=values, rows=rows, totals=totals, categories=categories, years=years,
            comparison=comparison, comparison_study=rows[0] if len(rows)==1 else None, example_codes=example_codes(),
            phases=query('SELECT * FROM phase ORDER BY phase_id'),
            category_options=query('SELECT * FROM emission_category ORDER BY category_name'),
            year_options=query('SELECT DISTINCT reporting_year FROM source_document ORDER BY reporting_year'),
            export_query=urlencode({k:v for k,v in values.items() if v != ''}))

    @app.get('/studies/<int:study_id>')
    def detail(study_id):
        found = query('SELECT * FROM study WHERE study_id=?', (study_id,))
        if not found:
            abort(404)
        values = {'q':'', 'phase':'', 'category':'', 'year':''}
        totals, categories, years = aggregates(values, study_id)
        where, params = where_for(values, study_id)
        records = query('SELECT er.emission_id,p.phase_name,ec.category_name,sd.document_name,sd.reporting_year,er.co2_kg ' + JOINS + where + ' ORDER BY sd.reporting_year,p.phase_id,ec.category_name', params)
        phases = query('SELECT p.phase_name,sp.start_year,sp.end_year FROM study_phase sp JOIN phase p ON p.phase_id=sp.phase_id WHERE sp.study_id=? ORDER BY p.phase_id,sp.start_year', (study_id,))
        return render_template('detail.html', study=found[0], records=records, phases=phases, totals=totals, categories=categories, years=years,
            comparison=grouped_categories(values, study_id), comparison_study=found[0], export_query='')


    # Read-only REST API. JSON results come from the same SQL queries as the HTML pages.
    # Example: /api/studies?q=ONC-001&phase=1&year=2025
    @app.get('/api/studies')
    def api_studies():
        values = filters()
        where, params = where_for(values)
        raw_limit = request.args.get('limit', '50')
        raw_offset = request.args.get('offset', '0')
        if (not raw_limit.isascii() or not raw_limit.isdigit()
                or not 1 <= len(raw_limit) <= 3 or not 1 <= int(raw_limit) <= 100):
            abort(400, 'limit must be an integer between 1 and 100.')
        if (not raw_offset.isascii() or not raw_offset.isdigit()
                or len(raw_offset) > 9):
            abort(400, 'offset must be a nonnegative integer.')
        limit, offset = int(raw_limit), int(raw_offset)
        from_clause = """FROM study s LEFT JOIN study_phase sp ON sp.study_id=s.study_id
            LEFT JOIN phase p ON p.phase_id=sp.phase_id
            LEFT JOIN emission_record er ON er.study_phase_id=sp.study_phase_id
            LEFT JOIN source_document sd ON sd.source_id=er.source_id
            LEFT JOIN emission_category ec ON ec.category_id=sd.category_id"""
        grouped = """SELECT s.study_id,s.study_code,s.study_name,
            COUNT(DISTINCT sp.phase_id) AS phases,
            COUNT(er.emission_id) AS records,COALESCE(SUM(er.co2_kg),0) AS kg """
        base = grouped + from_clause + where + ' GROUP BY s.study_id,s.study_code,s.study_name'
        total = query('SELECT COUNT(*) AS n FROM (' + base + ') AS matches', params)[0]['n']
        rows = query(base + ' ORDER BY s.study_id LIMIT ? OFFSET ?', [*params,limit,offset])
        return jsonify({
            'data': [{
                'study_id': int(row['study_id']),
                'study_code': row['study_code'].removeprefix('MOCK-'),
                'study_name': row['study_name'],
                'phase_count': int(row['phases']),
                'emission_record_count': int(row['records']),
                'total_co2_kg': round(float(row['kg']), 2)
            } for row in rows],
            'pagination': {'limit': limit, 'offset': offset, 'total': int(total)},
            'filters': values
        })

    @app.get('/api/studies/<int:study_id>')
    def api_study_detail(study_id):
        found = query('SELECT * FROM study WHERE study_id=?', (study_id,))
        if not found:
            return jsonify({'error': 'Study not found', 'status': 404}), 404
        study = found[0]
        phases = query("""SELECT p.phase_name,sp.start_year,sp.end_year
            FROM study_phase sp JOIN phase p ON p.phase_id=sp.phase_id
            WHERE sp.study_id=? ORDER BY p.phase_id,sp.start_year""", (study_id,))
        records = query("""SELECT er.emission_id,p.phase_name,ec.category_name,
            sd.document_name,sd.reporting_year,er.co2_kg """ + JOINS +
            ' WHERE s.study_id=? ORDER BY sd.reporting_year,p.phase_id,ec.category_name', (study_id,))
        return jsonify({
            'study_id': int(study['study_id']),
            'study_code': study['study_code'].removeprefix('MOCK-'),
            'study_name': study['study_name'],
            'phases': [dict(p) for p in phases],
            'emissions': [{
                'emission_id': int(row['emission_id']),
                'phase': row['phase_name'],
                'category': row['category_name'],
                'source_document': row['document_name'].removeprefix('MOCK_'),
                'reporting_year': int(row['reporting_year']),
                'co2_kg': round(float(row['co2_kg']), 2)
            } for row in records],
            'total_co2_kg': round(sum(float(row['co2_kg']) for row in records), 2)
        })

    @app.get('/api/emissions')
    def api_emissions():
        values = filters()
        totals, categories, years = aggregates(values)
        return jsonify({
            'filters': values,
            'study_count': int(totals['studies']),
            'record_count': int(totals['records']),
            'total_co2_kg': round(float(totals['kg']), 2),
            'by_category': [{'category': r['label'], 'co2_kg': round(float(r['kg']), 2)} for r in categories],
            'by_year': [{'year': int(r['label']), 'co2_kg': round(float(r['kg']), 2)} for r in years]
        })

    @app.get('/export.csv')
    def export():
        where, params = where_for(filters())
        rows = query('SELECT s.study_code,s.study_name,p.phase_name,ec.category_name,sd.document_name,sd.reporting_year,er.co2_kg ' + JOINS + where + ' ORDER BY s.study_code,p.phase_id,sd.reporting_year,ec.category_name', params)
        output = io.StringIO(newline='')
        writer = csv.writer(output)
        columns = ['study_code','study_name','phase_name','category_name','document_name','reporting_year','co2_kg']
        writer.writerow(columns)
        for row in rows:
            row['study_code'] = row['study_code'].removeprefix('MOCK-')
            # Protect spreadsheet users from formula injection in database text.
            writer.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for v in (row[c] for c in columns)])
        return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=clinical_trial_emissions.csv'})

    @app.get('/health')
    def health():
        query('SELECT 1 AS ok')
        return {'status':'ok', 'backend':app.config['DB_BACKEND']}

    @app.errorhandler(sqlite3.Error)
    @app.errorhandler(pymysql.MySQLError)
    def database_error(error):
        app.logger.error('Database request failed (%s)', type(error).__name__)
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Database temporarily unavailable', 'status': 503}), 503
        return render_template('error.html', title='Study data unavailable', message='We could not load the study data. Please try again shortly, or get in touch using the contact details on the About page.'), 503

    @app.errorhandler(404)
    @app.errorhandler(400)
    def request_error(error):
        if request.path.startswith('/api/'):
            return jsonify({'error': error.description, 'status': error.code}), error.code
        return render_template('error.html', title='Page not found' if error.code==404 else 'Invalid request', message=error.description), error.code

    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
        return response

    @app.cli.command('init-demo')
    def init_demo():
        """Create an independent SQLite database of fictional records."""
        if app.config['DB_BACKEND'] != 'sqlite':
            raise click.ClickException('Set DB_BACKEND=sqlite for this command; it never modifies MySQL.')
        path = Path(app.config['SQLITE_PATH'])
        if path.exists():
            raise click.ClickException('Demo already exists; choose a new SQLITE_PATH to create another.')
        init_sqlite(path)
        click.echo('Created demo: 12 studies, 36 study phases, 25 source documents, 360 emissions records.')

    @app.get('/api-example')
    def api_example():
        return render_template('api_example.html')

    return app


app = create_app()

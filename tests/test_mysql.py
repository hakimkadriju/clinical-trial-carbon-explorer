"""Real MySQL 8 integration, enabled in CI or with TEST_MYSQL_HOST.

Creates and drops only a unique ctce_test_* database; requires CREATE permission.
"""
import os
from pathlib import Path
import re
import uuid

import pymysql
import pytest

from app import create_app
from seed import mysql_seed

pytestmark = pytest.mark.skipif(not os.getenv('TEST_MYSQL_HOST'), reason='Requires an isolated MySQL 8 test server')


def execute_script(connection, script):
    script = re.sub(r'/\*!\d+\s*(.*?)\*/', r'\1', script, flags=re.S)
    script = '\n'.join(line for line in script.splitlines() if not line.strip().startswith('--'))
    with connection.cursor() as cursor:
        for statement in script.split(';'):
            if statement.strip():
                cursor.execute(statement)


def test_original_export_additive_seed_and_flask_mysql():
    name = 'ctce_test_' + uuid.uuid4().hex
    options = dict(host=os.environ['TEST_MYSQL_HOST'], port=int(os.getenv('TEST_MYSQL_PORT','3306')),
        user=os.getenv('TEST_MYSQL_USER','root'), password=os.getenv('TEST_MYSQL_PASSWORD',''), charset='utf8mb4', autocommit=True)
    connection = pymysql.connect(**options)
    try:
        with connection.cursor() as cursor:
            cursor.execute(f'CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci')
            cursor.execute(f'USE `{name}`')
        execute_script(connection, (Path(__file__).parents[1]/'sql/original_export.sql').read_text())
        execute_script(connection, mysql_seed())
        execute_script(connection, mysql_seed())
        with connection.cursor() as cursor:
            for table, expected in [('study',15),('phase',3),('emission_category',5),('study_phase',40),('source_document',31),('emission_record',366)]:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                assert cursor.fetchone()[0] == expected
            cursor.execute('SELECT SUM(co2_kg) FROM emission_record WHERE emission_id<=6')
            assert cursor.fetchone()[0] == 9900
        app = create_app({'TESTING':True, 'DB_BACKEND':'mysql', 'MYSQL_HOST':options['host'],
            'MYSQL_PORT':options['port'],'MYSQL_USER':options['user'],'MYSQL_PASSWORD':options['password'],'MYSQL_DATABASE':name})
        client = app.test_client()
        assert client.get('/').status_code == 200
        assert b'1 study found' in client.get('/studies?q=ONC-001').data
        assert b'0 studies found' in client.get('/studies?q=Oncology').data
        assert b'1 study found' in client.get('/studies?q=ABC1&phase=1&year=2025&category=1').data
        assert client.get('/studies/1').status_code == 200
        assert client.get('/export.csv?year=2026').status_code == 200
        assert client.get('/charts/studies/1.svg?year=2026').mimetype == 'image/svg+xml'
        assert b'0 studies found' in client.get('/studies?q=%25').data
        assert client.get('/health').json['backend']=='mysql'
    finally:
        with connection.cursor() as cursor:
            cursor.execute(f'DROP DATABASE IF EXISTS `{name}`')
        connection.close()


def test_teacher_snapshot_import_recreates_every_row():
    """Import the delivered SQL, comparing IDs/values to every delivered CSV."""
    import csv
    name = 'ctce_test_' + uuid.uuid4().hex
    options = dict(host=os.environ['TEST_MYSQL_HOST'], port=int(os.getenv('TEST_MYSQL_PORT','3306')),
        user=os.getenv('TEST_MYSQL_USER','root'), password=os.getenv('TEST_MYSQL_PASSWORD',''), charset='utf8mb4', autocommit=True)
    connection = pymysql.connect(**options)
    root = Path(__file__).parents[1]
    try:
        sql = (root/'sql/TrialGreenifier_demo_dump.sql').read_text(encoding='utf-8')
        # Replace the two schema directives only, never target a user's schema.
        sql = sql.replace('CREATE DATABASE `trialgreenifier_demo`',f'CREATE DATABASE `{name}`')
        sql = sql.replace('USE `trialgreenifier_demo`',f'USE `{name}`')
        execute_script(connection,sql)
        with connection.cursor() as cursor:
            for table in ['study','phase','emission_category','study_phase','source_document','emission_record']:
                with (root/f'data/demo_snapshot/{table}.csv').open(encoding='utf-8',newline='') as file:
                    reader = csv.reader(file)
                    next(reader)
                    expected = list(reader)
                if table=='emission_record':
                    # MySQL's plain FLOAT text output can shorten to six significant
                    # digits. CAST inside SQL verifies actual stored decimal precision.
                    cursor.execute('SELECT emission_id,study_phase_id,source_id,CAST(co2_kg AS DECIMAL(15,2)) FROM emission_record ORDER BY emission_id')
                else:
                    cursor.execute(f'SELECT * FROM {table} ORDER BY 1')
                actual = cursor.fetchall()
                assert len(actual) == len(expected)
                for found,wanted in zip(actual,expected):
                    if table=='emission_record':
                        assert list(map(str,found[:3])) == wanted[:3]
                        # Original schema stores FLOAT; compare the supplied 0.01 kg precision.
                        from decimal import Decimal
                        assert found[3] == Decimal(wanted[3])
                    else:
                        assert list(map(str,found)) == wanted
        app = create_app({'TESTING':True,'DB_BACKEND':'mysql','MYSQL_HOST':options['host'],
            'MYSQL_PORT':options['port'],'MYSQL_USER':options['user'],'MYSQL_PASSWORD':options['password'],'MYSQL_DATABASE':name})
        client = app.test_client()
        assert b'12 studies found' in client.get('/studies').data
        assert b'1 study found' in client.get('/studies?q=ONC-001').data
        assert client.get('/charts/studies/1.svg').status_code==200
    finally:
        with connection.cursor() as cursor:
            cursor.execute(f'DROP DATABASE IF EXISTS `{name}`')
        connection.close()

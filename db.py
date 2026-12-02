"""Request-scoped database connections; SELECTs use bound parameters."""
import sqlite3
from pathlib import Path

import pymysql
from flask import current_app, g


def get_db():
    if 'db' not in g:
        if current_app.config['DB_BACKEND'] == 'mysql':
            g.db = pymysql.connect(
                host=current_app.config['MYSQL_HOST'],
                port=current_app.config['MYSQL_PORT'],
                database=current_app.config['MYSQL_DATABASE'],
                user=current_app.config['MYSQL_USER'],
                password=current_app.config['MYSQL_PASSWORD'],
                charset='utf8mb4', cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=5, read_timeout=15, autocommit=True,
            )
        else:
            path = Path(current_app.config['SQLITE_PATH']).resolve()
            # A missing demo must never silently become an empty database.
            g.db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
            g.db.row_factory = sqlite3.Row
            g.db.execute('PRAGMA foreign_keys=ON')
    return g.db


def query(sql, params=()):
    if current_app.config['DB_BACKEND'] == 'mysql':
        with get_db().cursor() as cursor:
            cursor.execute(sql.replace('?', '%s'), params)
            return list(cursor.fetchall())
    return [dict(row) for row in get_db().execute(sql, params).fetchall()]


def close_db(error=None):
    connection = g.pop('db', None)
    if connection is not None:
        connection.close()

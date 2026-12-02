"""
SmartMoney - Database Abstraction Layer
Seamlessly supports MySQL and built-in SQLite fallback.
"""
import os
import sqlite3
import re
import config

_using_mysql = False
_mysql_conn = None

def get_connection():
    """Returns an active database connection (MySQL or SQLite)."""
    global _using_mysql
    
    # Attempt MySQL if DB_TYPE is 'mysql' or 'auto'
    if config.DB_TYPE in ('mysql', 'auto'):
        try:
            import pymysql
            conn = pymysql.connect(
                host=config.MYSQL_HOST,
                port=config.MYSQL_PORT,
                user=config.MYSQL_USER,
                password=config.MYSQL_PASSWORD,
                database=config.MYSQL_DATABASE,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
            _using_mysql = True
            return conn
        except Exception:
            pass  # Fall back to SQLite

    # SQLite fallback
    _using_mysql = False
    conn = sqlite3.connect(config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def is_mysql():
    return _using_mysql

def query_db(query, args=(), one=False):
    """Executes a SELECT query and returns list of dicts (or single dict)."""
    conn = get_connection()
    try:
        if _using_mysql:
            with conn.cursor() as cursor:
                # Replace SQLite placeholder ? with %s if needed
                formatted_query = query.replace('?', '%s')
                cursor.execute(formatted_query, args)
                rv = cursor.fetchall()
                return (rv[0] if rv else None) if one else rv
        else:
            cur = conn.cursor()
            # Replace %s with ? for SQLite
            formatted_query = query.replace('%s', '?')
            cur.execute(formatted_query, args)
            rv = cur.fetchall()
            cur.close()
            results = [dict(row) for row in rv]
            return (results[0] if results else None) if one else results
    finally:
        conn.close()

def execute_db(query, args=()):
    """Executes an INSERT, UPDATE, or DELETE query and returns lastrowid."""
    conn = get_connection()
    try:
        if _using_mysql:
            with conn.cursor() as cursor:
                formatted_query = query.replace('?', '%s')
                cursor.execute(formatted_query, args)
                conn.commit()
                return cursor.lastrowid
        else:
            cur = conn.cursor()
            formatted_query = query.replace('%s', '?')
            cur.execute(formatted_query, args)
            conn.commit()
            last_id = cur.lastrowid
            cur.close()
            return last_id
    finally:
        conn.close()

def init_db():
    """Initializes the database schema if tables do not exist."""
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    if not os.path.exists(schema_path):
        return

    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn = get_connection()
    try:
        if _using_mysql:
            with conn.cursor() as cursor:
                statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
                for stmt in statements:
                    cursor.execute(stmt)
                conn.commit()
        else:
            # Adjust MySQL specific AUTO_INCREMENT syntax for SQLite
            sqlite_schema = schema_sql.replace('AUTO_INCREMENT', 'AUTOINCREMENT')
            conn.executescript(sqlite_schema)
            conn.commit()
    finally:
        conn.close()

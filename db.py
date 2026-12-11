"""Database access layer.

RULE: every SQL statement is a *literal* string and every value goes through a
server-side prepared-statement parameter (%s placeholder). Nothing is ever
concatenated/formatted into SQL. tests/test_security.py enforces this with an AST scan.
"""
from contextlib import contextmanager
from datetime import datetime
from zoneinfo import ZoneInfo

import mysql.connector
from flask import current_app, g


def now():
    """Current local time (naive datetime in the configured timezone)."""
    return datetime.now(ZoneInfo(current_app.config["TIMEZONE"])).replace(microsecond=0, tzinfo=None)


def today():
    return now().date()


def get_conn():
    if "db" not in g:
        c = current_app.config
        g.db = mysql.connector.connect(
            host=c["DB_HOST"], port=c["DB_PORT"], user=c["DB_USER"], password=c["DB_PASSWORD"],
            database=c["DB_NAME"], charset="utf8mb4", collation="utf8mb4_unicode_ci",
            autocommit=True, connection_timeout=10,
        )
    return g.db


def close_conn(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        try:
            if conn.in_transaction:
                conn.rollback()
        finally:
            conn.close()


def _run(sql, params):
    cur = get_conn().cursor(prepared=True, dictionary=True)
    try:
        cur.execute(sql, tuple(params))
        if cur.with_rows:
            return cur.fetchall(), cur.rowcount, cur.lastrowid
        return [], cur.rowcount, cur.lastrowid
    finally:
        cur.close()


def q_all(sql, params=()):
    return _run(sql, params)[0]


def q_one(sql, params=()):
    rows = _run(sql, params)[0]
    return rows[0] if rows else None


def execute(sql, params=()):
    """Run INSERT/UPDATE/DELETE. Returns (affected_rows, last_insert_id)."""
    _rows, count, last_id = _run(sql, params)
    return count, last_id


@contextmanager
def transaction():
    conn = get_conn()
    if conn.in_transaction:  # nested: join the outer one
        yield
        return
    conn.start_transaction()
    try:
        yield
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def audit(user_id, action, entity, entity_id=None, detail=None):
    execute(
        "INSERT INTO audit_log (user_id, action, entity, entity_id, detail, created_at) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (user_id, action, entity, entity_id, (detail or "")[:255] or None, now()),
    )

"""SQLite access layer.

Every statement in the project goes through sqlite3's parameter binding (``?``
placeholders): user input is never concatenated into SQL text.
"""
import sqlite3
from contextlib import contextmanager

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('customer', 'director')),
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS packages (
    pkg_key        TEXT PRIMARY KEY,
    nation         TEXT NOT NULL,
    eyebrow        TEXT NOT NULL,
    title          TEXT NOT NULL,
    description    TEXT NOT NULL,
    price          INTEGER NOT NULL CHECK (price >= 0),
    duration       TEXT NOT NULL,
    slots          INTEGER NOT NULL CHECK (slots >= 0),
    active         INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
    image          TEXT NOT NULL,
    hero_image     TEXT,
    director_image TEXT,
    color          TEXT NOT NULL,
    stops          TEXT NOT NULL,
    itinerary      TEXT NOT NULL,
    sort_order     INTEGER NOT NULL,
    created_at     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    id              TEXT PRIMARY KEY,
    invoice_ref     TEXT NOT NULL UNIQUE,
    user_id         TEXT NOT NULL REFERENCES users(id),
    customer_name   TEXT NOT NULL,
    customer_email  TEXT NOT NULL,
    package_key     TEXT NOT NULL,
    package_title   TEXT NOT NULL,
    nation          TEXT NOT NULL,
    travel_date     TEXT NOT NULL,
    travelers_count INTEGER NOT NULL CHECK (travelers_count >= 1),
    unit_price      INTEGER NOT NULL CHECK (unit_price >= 0),
    total_amount    INTEGER NOT NULL CHECK (total_amount >= 0),
    status          TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'Confirmed', 'Cancelled')),
    payment_status  TEXT NOT NULL DEFAULT 'Unpaid'
                    CHECK (payment_status IN ('Unpaid', 'Paid', 'Voided')),
    created_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bookings_user    ON bookings (user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status  ON bookings (status);
CREATE INDEX IF NOT EXISTS idx_bookings_package ON bookings (package_key);

CREATE TABLE IF NOT EXISTS passengers (
    id          TEXT PRIMARY KEY,
    booking_id  TEXT NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    full_name   TEXT NOT NULL,
    age         INTEGER NOT NULL CHECK (age BETWEEN 1 AND 120),
    passport_no TEXT NOT NULL,
    dietary     TEXT NOT NULL DEFAULT 'None',
    position    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_passengers_booking ON passengers (booking_id);

CREATE TABLE IF NOT EXISTS tickets (
    id             TEXT PRIMARY KEY,
    ticket_ref     TEXT NOT NULL UNIQUE,
    kind           TEXT NOT NULL CHECK (kind IN ('inquiry', 'services')),
    type_label     TEXT NOT NULL,
    user_id        TEXT NOT NULL REFERENCES users(id),
    name           TEXT NOT NULL,
    email          TEXT NOT NULL,
    phone          TEXT NOT NULL DEFAULT '',
    topic          TEXT NOT NULL,
    message        TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'Open'
                   CHECK (status IN ('Open', 'In Progress', 'Resolved')),
    director_reply TEXT NOT NULL DEFAULT '',
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tickets_user   ON tickets (user_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets (status);

CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id   TEXT NOT NULL,
    action     TEXT NOT NULL,
    entity     TEXT NOT NULL,
    entity_id  TEXT NOT NULL,
    detail     TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(current_app.config["DATABASE"], isolation_level=None, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        g.db = conn
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


@contextmanager
def transaction():
    """Serialised write transaction (BEGIN IMMEDIATE) so slot counts can't be oversold."""
    conn = get_db()
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


def init_db(app):
    with app.app_context():
        get_db().executescript(SCHEMA)

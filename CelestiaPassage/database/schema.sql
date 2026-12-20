-- =============================================================================
--  Celestia Passage - database schema (SQLite 3)
-- =============================================================================
--  Exported from the Flask backend: CelestiaPassage/celestia/db.py (SCHEMA).
--  The statements below are identical to what the app creates on start-up, so
--  loading this file first and running the app afterwards is safe.
--
--  Load it (run from the CelestiaPassage/ folder):
--      sqlite3 instance/celestia.db < database/schema.sql
--      sqlite3 instance/celestia.db < database/seed.sql
--
--  Relationships
--      users 1---* bookings 1---* passengers
--      users 1---* tickets
--      packages <-- bookings.package_key  (matched by value only, no foreign key)
--      audit_log  stands alone
--
--  Conventions
--      IDs         text with a prefix (USR-, BK-, PAX-, TKT-), assigned by the backend
--      Timestamps  ISO-8601 UTC text, e.g. 2026-12-17T04:21:00Z
--      Money       whole Philippine pesos (INTEGER, no decimals)
--      Booleans    INTEGER 0/1 guarded by a CHECK constraint
--
--  Safe to re-run: every statement is CREATE ... IF NOT EXISTS.
-- =============================================================================

PRAGMA foreign_keys = ON;   -- per-connection setting; the app also turns it on

-- ---------------------------------------------------------------------------
-- users: every account. role picks the side of the site you get:
--   'customer' = traveler portal, 'director' = admin console.
--   password_hash is a Werkzeug scrypt hash, never the plain password.
--   email is unique ignoring upper/lower case (COLLATE NOCASE).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('customer', 'director')),
    created_at    TEXT NOT NULL
);

-- ---------------------------------------------------------------------------
-- packages: the journey catalogue, one row per nation (pkg_key is the slug).
--   slots  = seats still open. The backend subtracts them when a booking is made
--            and adds them back when a booking is cancelled or a passenger removed.
--   active = 0 hides a package from customers without deleting it.
--   stops / itinerary hold JSON text; the API decodes them for the front-end.
--   sort_order sets the display order. hero_image / director_image are optional.
-- ---------------------------------------------------------------------------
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

-- ---------------------------------------------------------------------------
-- bookings: one reservation = one invoice (invoice_ref).
--   package_title, nation and unit_price are copied from the package at booking
--   time, and package_key has no foreign key, so booking history survives if a
--   package is later repriced or deleted.
--   status and payment_status move together:
--     Pending -> Unpaid | Confirmed -> Paid | Cancelled -> Voided
-- ---------------------------------------------------------------------------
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

-- ---------------------------------------------------------------------------
-- passengers: the manifest for a booking. Rows are removed automatically with
--   their booking (ON DELETE CASCADE). position keeps the order they were entered in.
-- ---------------------------------------------------------------------------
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

-- ---------------------------------------------------------------------------
-- tickets: customer inquiries (kind = 'inquiry') and travel-service requests
--   (kind = 'services'). The director answers through status + director_reply.
-- ---------------------------------------------------------------------------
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

-- ---------------------------------------------------------------------------
-- audit_log: insert-only trail of director actions (status changes, edits, deletes).
--   No foreign keys on purpose, so entries remain after the thing they describe is gone.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id   TEXT NOT NULL,
    action     TEXT NOT NULL,
    entity     TEXT NOT NULL,
    entity_id  TEXT NOT NULL,
    detail     TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

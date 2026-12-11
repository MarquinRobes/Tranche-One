"""`flask init-db` : builds the schema + seed (trusted static .sql files) and creates demo accounts/slots/bookings.

The DDL files are our own static scripts (not user input), so they run through a plain cursor
(DDL cannot be prepared). All demo DATA is inserted with prepared statements."""
import re
from datetime import timedelta
from pathlib import Path

import click
import mysql.connector
from werkzeug.security import generate_password_hash

DB_DIR = Path(__file__).resolve().parent / "database"
DEMO_PASSWORD_CUSTOMER = "Customer123"
DEMO_PASSWORD_DIRECTOR = "Director123"


def split_sql(text):
    """Split a script into statements, respecting quotes and -- comments."""
    stmts, buf, i, n = [], [], 0, len(text)
    quote = None
    while i < n:
        c = text[i]
        if quote:
            buf.append(c)
            if c == "\\" and i + 1 < n:
                buf.append(text[i + 1]); i += 1
            elif c == quote:
                if i + 1 < n and text[i + 1] == quote:
                    buf.append(text[i + 1]); i += 1
                else:
                    quote = None
        elif c in ("'", '"', "`"):
            quote = c; buf.append(c)
        elif c == "-" and text.startswith("--", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif c == ";":
            s = "".join(buf).strip()
            if s:
                stmts.append(s)
            buf = []
        else:
            buf.append(c)
        i += 1
    s = "".join(buf).strip()
    if s:
        stmts.append(s)
    return stmts


def run_script(cur, path):
    for st in split_sql(Path(path).read_text(encoding="utf-8")):
        if re.match(r"(?i)^(CREATE\s+DATABASE|USE)\b", st):
            continue  # the target database is chosen by CP_DB_NAME, not by the script
        cur.execute(st)


def build(config, with_demo=True):
    name = config["DB_NAME"]
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", name):
        raise click.ClickException("CP_DB_NAME may only contain letters, digits and underscores.")
    kw = dict(host=config["DB_HOST"], port=config["DB_PORT"], user=config["DB_USER"],
              password=config["DB_PASSWORD"], charset="utf8mb4")
    root = mysql.connector.connect(**kw)
    cur = root.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS `%s` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci" % name)
    root.database = name
    cur.execute("SET NAMES utf8mb4")
    run_script(cur, DB_DIR / "schema.sql")
    run_script(cur, DB_DIR / "seed.sql")
    root.commit()
    cur.close()
    root.close()
    if with_demo:
        demo(config)


def demo(config):
    """Demo users, slots and bookings (all through prepared statements)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    conn = mysql.connector.connect(host=config["DB_HOST"], port=config["DB_PORT"], user=config["DB_USER"],
                                   password=config["DB_PASSWORD"], database=config["DB_NAME"], charset="utf8mb4")
    cur = conn.cursor(prepared=True)
    t = datetime.now(ZoneInfo(config["TIMEZONE"])).replace(microsecond=0, tzinfo=None)
    d0 = t.date()
    users = [
        ("director", "Celestia Director", "director@celestiapassage.test", "+63 969 123 4567", DEMO_PASSWORD_DIRECTOR),
        ("customer", "Lumine Aether", "lumine@example.com", "+63 917 000 0001", DEMO_PASSWORD_CUSTOMER),
        ("customer", "Paimon Guide", "paimon@example.com", "+63 917 000 0002", DEMO_PASSWORD_CUSTOMER),
        ("customer", "Kaeya Alberich", "kaeya@example.com", None, DEMO_PASSWORD_CUSTOMER),
    ]
    for role, name, email, phone, pw in users:
        cur.execute("INSERT INTO users (role_id, full_name, email, phone, password_hash, created_at) VALUES "
                    "((SELECT role_id FROM roles WHERE name = %s), %s, %s, %s, %s, %s)",
                    (role, name, email, phone, generate_password_hash(pw), t))
    # slots: 3 upcoming per package (+1 past for package 1 to demo 'completed')
    for pid in range(1, 8):
        for k, (off, cap) in enumerate(((30, 12), (60, 10), (95, 8))):
            cur.execute("INSERT INTO package_slots (package_id, departure_date, capacity, is_open) VALUES (%s, %s, %s, 1)",
                        (pid, d0 + timedelta(days=off + pid), cap))
    cur.execute("INSERT INTO package_slots (package_id, departure_date, capacity, is_open) VALUES (1, %s, 10, 0)",
                (d0 - timedelta(days=20),))

    def slot(pid, nth):
        cur.execute("SELECT slot_id FROM package_slots WHERE package_id = %s ORDER BY departure_date LIMIT %s, 1",
                    (pid, nth))
        return cur.fetchone()[0]

    def user(email):
        cur.execute("SELECT user_id FROM users WHERE email = %s", (email,))
        return cur.fetchone()[0]

    def booking(ref, email, sl, trav, price, status, deadline_h, lines, pax=()):
        cur.execute("INSERT INTO bookings (reference, user_id, slot_id, travelers, unit_price, status_id, payment_deadline, "
                    "created_at, updated_at) VALUES (%s, %s, %s, %s, %s, (SELECT status_id FROM booking_statuses WHERE name = %s), %s, %s, %s)",
                    (ref, user(email), sl, trav, price, status, t + timedelta(hours=deadline_h), t - timedelta(hours=5), t))
        bid = cur.lastrowid
        for desc, addon, qty, up in lines:
            cur.execute("INSERT INTO booking_items (booking_id, addon_id, description, quantity, unit_price) VALUES (%s, %s, %s, %s, %s)",
                        (bid, addon, desc, qty, up))
        cur.execute("INSERT INTO invoices (booking_id, invoice_number, issued_at, due_at) VALUES (%s, %s, %s, %s)",
                    (bid, "INV-%d-%06d" % (t.year, bid), t - timedelta(hours=5), t + timedelta(hours=deadline_h)))
        for p in pax:
            cur.execute("INSERT INTO passengers (booking_id, full_name, birth_date, nationality, passport_no, dietary_notes) "
                        "VALUES (%s, %s, %s, %s, %s, %s)", (bid,) + p)

    booking("CP-A1B2C3", "lumine@example.com", slot(1, 1), 2, 12500, "pending", 30,
            [("The City of Freedom Expedition - package fare", None, 2, 12500), ("Airport transfer (round trip)", 1, 2, 1500)],
            [("Lumine Aether", "1999-03-14", "Filipino", "P1234567A"[:8], None)])
    booking("CP-D4E5F6", "paimon@example.com", slot(3, 1), 4, 18000, "confirmed", 40,
            [("The Realm of Eternal Thunder - package fare", None, 4, 18000), ("Private guide (full day)", 4, 1, 3500)],
            [("Paimon Guide", "2001-07-01", "Filipino", None, "Vegetarian")])
    booking("CP-G7H8J9", "kaeya@example.com", slot(5, 0), 2, 20000, "pending", 12,
            [("The Capital of Justice, Steam, and Aquanics - package fare", None, 2, 20000)])
    cur.execute("SELECT slot_id FROM package_slots WHERE package_id = 1 AND is_open = 0")
    past = cur.fetchone()[0]
    booking("CP-K2M3N4", "lumine@example.com", past, 2, 12500, "completed", -400,
            [("The City of Freedom Expedition - package fare", None, 2, 12500)],
            [("Lumine Aether", "1999-03-14", "Filipino", None, None), ("Aether Traveler", "1998-11-02", "Filipino", None, None)])
    conn.commit()
    cur.close()
    conn.close()


def register_cli(app):
    @app.cli.command("init-db")
    @click.option("--no-demo", is_flag=True, help="Skip demo users/slots/bookings.")
    def init_db(no_demo):
        """(Re)create the database tables and load data. DESTROYS existing data."""
        build(app.config, with_demo=not no_demo)
        click.echo("Database ready: %s" % app.config["DB_NAME"])
        if not no_demo:
            click.echo("Director : director@celestiapassage.test / %s" % DEMO_PASSWORD_DIRECTOR)
            click.echo("Customer : lumine@example.com / %s" % DEMO_PASSWORD_CUSTOMER)

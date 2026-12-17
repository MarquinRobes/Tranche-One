"""All SQL lives here. Every query is a constant string executed with bound parameters;
the only dynamic parts are fixed fragments chosen by the code (never user text) and
``?`` placeholder lists."""
import json
import re
import secrets
from datetime import datetime, timezone

from .validators import like_pattern


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def new_id(prefix):
    return f"{prefix}-{secrets.token_hex(4).upper()}"


def new_reference(prefix):
    year = datetime.now(timezone.utc).year
    return f"{prefix}-{year}-{secrets.randbelow(900000) + 100000}"


def _rows(cursor):
    return [dict(row) for row in cursor.fetchall()]


def _placeholders(count):
    return ",".join("?" * count)


# --------------------------------------------------------------------------- users
def get_user(db, user_id):
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def get_user_by_email(db, email):
    row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    return dict(row) if row else None


def insert_user(db, name, email, password_hash, role, user_id=None):
    user_id = user_id or new_id("USR")
    db.execute(
        "INSERT INTO users (id, name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, name, email, password_hash, role, now_iso()),
    )
    return user_id


# ------------------------------------------------------------------------ packages
_PACKAGE_COLUMNS = "pkg_key, nation, eyebrow, title, description, price, duration, slots, active, image, hero_image, director_image, color, stops, itinerary"


def _package(row):
    package = dict(row)
    package["stops"] = json.loads(package["stops"])
    package["itinerary"] = json.loads(package["itinerary"])
    package["active"] = bool(package["active"])
    return package


def list_packages(db, *, active_only=False, q="", max_price=None, available_only=False):
    clauses, params = [], []
    if active_only:
        clauses.append("active = 1")
    if q:
        pattern = like_pattern(q)
        clauses.append("(nation LIKE ? ESCAPE '\\' OR title LIKE ? ESCAPE '\\' OR stops LIKE ? ESCAPE '\\')")
        params.extend([pattern, pattern, pattern])
    if max_price is not None:
        clauses.append("price <= ?")
        params.append(max_price)
    if available_only:
        clauses.append("slots > 0")
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    cursor = db.execute(
        f"SELECT {_PACKAGE_COLUMNS} FROM packages{where} ORDER BY sort_order, pkg_key", params
    )
    return [_package(r) for r in cursor.fetchall()]


def get_package(db, key):
    row = db.execute(f"SELECT {_PACKAGE_COLUMNS} FROM packages WHERE pkg_key = ?", (key,)).fetchone()
    return _package(row) if row else None


def insert_package(db, key, data, *, image, color, stops, itinerary, hero_image=None, director_image=None):
    db.execute(
        """INSERT INTO packages (pkg_key, nation, eyebrow, title, description, price, duration, slots,
                                 active, image, hero_image, director_image, color, stops, itinerary,
                                 sort_order, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                   (SELECT COALESCE(MAX(sort_order), 0) + 1 FROM packages), ?)""",
        (key, data["nation"], data["eyebrow"], data["title"], data["description"], data["price"],
         data["duration"], data["slots"], int(data["active"]), image, hero_image, director_image,
         color, json.dumps(stops), json.dumps(itinerary), now_iso()),
    )


def update_package(db, key, data):
    cursor = db.execute(
        """UPDATE packages SET nation = ?, eyebrow = ?, title = ?, description = ?, price = ?,
                               duration = ?, slots = ?, active = ?
           WHERE pkg_key = ?""",
        (data["nation"], data["eyebrow"], data["title"], data["description"], data["price"],
         data["duration"], data["slots"], int(data["active"]), key),
    )
    return cursor.rowcount == 1


def delete_package(db, key):
    return db.execute("DELETE FROM packages WHERE pkg_key = ?", (key,)).rowcount == 1


def take_slots(db, key, count, *, require_active=True):
    """Atomically remove slots; returns False when there are not enough."""
    if require_active:
        cursor = db.execute(
            "UPDATE packages SET slots = slots - ? WHERE pkg_key = ? AND slots >= ? AND active = 1",
            (count, key, count))
    else:
        cursor = db.execute(
            "UPDATE packages SET slots = slots - ? WHERE pkg_key = ? AND slots >= ?",
            (count, key, count))
    return cursor.rowcount == 1


def return_slots(db, key, count):
    db.execute("UPDATE packages SET slots = slots + ? WHERE pkg_key = ?", (count, key))


def slug_exists(db, key):
    return db.execute("SELECT 1 FROM packages WHERE pkg_key = ?", (key,)).fetchone() is not None


# ------------------------------------------------------------------------- bookings
def _attach_passengers(db, bookings):
    if not bookings:
        return bookings
    by_id = {b["id"]: b for b in bookings}
    for b in bookings:
        b["passengers"] = []
    ids = list(by_id)
    for start in range(0, len(ids), 500):
        chunk = ids[start:start + 500]
        cursor = db.execute(
            f"SELECT * FROM passengers WHERE booking_id IN ({_placeholders(len(chunk))}) ORDER BY position, rowid",
            chunk,
        )
        for row in cursor.fetchall():
            by_id[row["booking_id"]]["passengers"].append(dict(row))
    return bookings


def list_bookings(db, *, user_id=None, q="", status=None):
    clauses, params = [], []
    if user_id:
        clauses.append("user_id = ?")
        params.append(user_id)
    if status:
        clauses.append("status = ?")
        params.append(status)
    if q:
        pattern = like_pattern(q)
        clauses.append("(invoice_ref LIKE ? ESCAPE '\\' OR customer_name LIKE ? ESCAPE '\\' OR nation LIKE ? ESCAPE '\\')")
        params.extend([pattern, pattern, pattern])
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    cursor = db.execute(f"SELECT * FROM bookings{where} ORDER BY created_at DESC, rowid DESC", params)
    return _attach_passengers(db, _rows(cursor))


def get_booking(db, booking_id):
    row = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if not row:
        return None
    return _attach_passengers(db, [dict(row)])[0]


def insert_booking(db, booking, passengers):
    db.execute(
        """INSERT INTO bookings (id, invoice_ref, user_id, customer_name, customer_email, package_key,
                                 package_title, nation, travel_date, travelers_count, unit_price,
                                 total_amount, status, payment_status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (booking["id"], booking["invoice_ref"], booking["user_id"], booking["customer_name"],
         booking["customer_email"], booking["package_key"], booking["package_title"], booking["nation"],
         booking["travel_date"], booking["travelers_count"], booking["unit_price"],
         booking["total_amount"], booking.get("status", "Pending"),
         booking.get("payment_status", "Unpaid"), booking.get("created_at") or now_iso()),
    )
    for position, pax in enumerate(passengers):
        insert_passenger(db, booking["id"], pax, position)


def insert_passenger(db, booking_id, pax, position):
    db.execute(
        """INSERT INTO passengers (id, booking_id, full_name, age, passport_no, dietary, position)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (pax.get("id") or new_id("PAX"), booking_id, pax["fullName"], pax["age"], pax["passportNo"],
         pax["dietary"], position),
    )


def update_booking_status(db, booking_id, status, payment_status):
    db.execute("UPDATE bookings SET status = ?, payment_status = ? WHERE id = ?",
               (status, payment_status, booking_id))


def update_passenger(db, booking_id, pax):
    return db.execute(
        """UPDATE passengers SET full_name = ?, age = ?, passport_no = ?, dietary = ?
           WHERE id = ? AND booking_id = ?""",
        (pax["fullName"], pax["age"], pax["passportNo"], pax["dietary"], pax["id"], booking_id),
    ).rowcount == 1


def delete_passenger(db, booking_id, passenger_id):
    return db.execute("DELETE FROM passengers WHERE id = ? AND booking_id = ?",
                      (passenger_id, booking_id)).rowcount == 1


def recalc_booking_totals(db, booking_id):
    db.execute(
        """UPDATE bookings
           SET travelers_count = (SELECT COUNT(*) FROM passengers WHERE booking_id = bookings.id),
               total_amount = unit_price * (SELECT COUNT(*) FROM passengers WHERE booking_id = bookings.id)
           WHERE id = ?""",
        (booking_id,),
    )


def delete_booking(db, booking_id):
    return db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,)).rowcount == 1


# --------------------------------------------------------------------------- tickets
def list_tickets(db, *, user_id=None, q="", kind=None, status=None):
    clauses, params = [], []
    if user_id:
        clauses.append("user_id = ?")
        params.append(user_id)
    if kind:
        clauses.append("kind = ?")
        params.append(kind)
    if status:
        clauses.append("status = ?")
        params.append(status)
    if q:
        pattern = like_pattern(q)
        clauses.append("(ticket_ref LIKE ? ESCAPE '\\' OR name LIKE ? ESCAPE '\\' OR email LIKE ? ESCAPE '\\' "
                       "OR topic LIKE ? ESCAPE '\\' OR message LIKE ? ESCAPE '\\')")
        params.extend([pattern] * 5)
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    return _rows(db.execute(f"SELECT * FROM tickets{where} ORDER BY created_at DESC, rowid DESC", params))


def get_ticket(db, ticket_id):
    row = db.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row) if row else None


def insert_ticket(db, ticket):
    db.execute(
        """INSERT INTO tickets (id, ticket_ref, kind, type_label, user_id, name, email, phone, topic,
                                message, status, director_reply, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (ticket["id"], ticket["ticket_ref"], ticket["kind"], ticket["type_label"], ticket["user_id"],
         ticket["name"], ticket["email"], ticket["phone"], ticket["topic"], ticket["message"],
         ticket.get("status", "Open"), ticket.get("director_reply", ""),
         ticket.get("created_at") or now_iso(), ticket.get("updated_at") or now_iso()),
    )


def update_ticket(db, ticket_id, status, director_reply):
    return db.execute(
        "UPDATE tickets SET status = ?, director_reply = ?, updated_at = ? WHERE id = ?",
        (status, director_reply, now_iso(), ticket_id),
    ).rowcount == 1


def delete_ticket(db, ticket_id):
    return db.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,)).rowcount == 1


# ------------------------------------------------------------------------------ KPIs
def director_kpis(db):
    booking = db.execute(
        """SELECT COUNT(*) AS total,
                  COALESCE(SUM(CASE WHEN status IN ('Pending', 'Confirmed') THEN 1 ELSE 0 END), 0) AS open_count,
                  COALESCE(SUM(CASE WHEN status != 'Cancelled' THEN total_amount ELSE 0 END), 0) AS revenue
           FROM bookings"""
    ).fetchone()
    active_packages = db.execute("SELECT COUNT(*) FROM packages WHERE active = 1").fetchone()[0]
    open_tickets = db.execute("SELECT COUNT(*) FROM tickets WHERE status != 'Resolved'").fetchone()[0]
    return {
        "totalBookings": booking["total"],
        "pendingConfirmedBookings": booking["open_count"],
        "activePackages": active_packages,
        "totalRevenue": booking["revenue"],
        "openTickets": open_tickets,
    }


# ------------------------------------------------------------------------ audit trail
def write_audit(db, actor_id, action, entity, entity_id, detail=""):
    db.execute(
        "INSERT INTO audit_log (actor_id, action, entity, entity_id, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (actor_id, action, entity, entity_id, detail[:300], now_iso()),
    )


def slugify(nation):
    slug = re.sub(r"[^a-z0-9]", "", nation.lower())
    if not slug or not slug[0].isalpha():
        slug = f"pkg{slug}" if slug else f"pkg{secrets.token_hex(3)}"
    return slug[:40]

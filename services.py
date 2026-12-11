"""Shared business logic (booking lookup, status workflow, countdowns, passenger validation)."""
from datetime import datetime, time
from zoneinfo import ZoneInfo

from flask import current_app

import validators as v
from db import audit, execute, now, q_all, q_one, transaction

TRANSITIONS = {"pending": {"confirmed", "cancelled"}, "confirmed": {"completed", "cancelled"}}
STATUSES = ("pending", "confirmed", "cancelled", "completed")
PASSENGER_EDITABLE = ("pending", "confirmed")   # customers may edit manifests only while the trip is live


def load_booking(booking_id, user_id=None):
    """Fetch one booking. When user_id is given the row must belong to that user (IDOR protection)."""
    return q_one(
        "SELECT b.booking_id, b.reference, b.user_id, b.travelers, b.unit_price, b.payment_deadline, "
        "b.cancel_reason, b.created_at, b.updated_at, st.name AS status, s.slot_id, s.departure_date, "
        "p.package_id, p.title, p.days, p.nights, p.image_file, n.slug AS nation_slug, n.name AS nation_name, "
        "u.full_name AS customer_name, u.email AS customer_email, u.phone AS customer_phone, "
        "t.total_amount, i.invoice_number, i.issued_at, i.due_at "
        "FROM bookings b "
        "JOIN booking_statuses st ON st.status_id = b.status_id "
        "JOIN package_slots s ON s.slot_id = b.slot_id "
        "JOIN packages p ON p.package_id = s.package_id "
        "JOIN nations n ON n.nation_id = p.nation_id "
        "JOIN users u ON u.user_id = b.user_id "
        "JOIN v_booking_totals t ON t.booking_id = b.booking_id "
        "LEFT JOIN invoices i ON i.booking_id = b.booking_id "
        "WHERE b.booking_id = %s AND (%s IS NULL OR b.user_id = %s)",
        (booking_id, user_id, user_id),
    )


def booking_items(booking_id):
    return q_all(
        "SELECT item_id, description, quantity, unit_price, quantity * unit_price AS line_total "
        "FROM booking_items WHERE booking_id = %s ORDER BY item_id", (booking_id,))


def booking_passengers(booking_id):
    return q_all(
        "SELECT passenger_id, full_name, birth_date, nationality, passport_no, dietary_notes "
        "FROM passengers WHERE booking_id = %s ORDER BY passenger_id", (booking_id,))


def _fmt_remaining(seconds):
    seconds = int(seconds)
    d, rem = divmod(seconds, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    if d:
        return f"{d}d {h}h {m}m"
    return f"{h}h {m}m"


def countdown(b):
    """Pending -> time left to pay. Confirmed -> time to departure. Otherwise None."""
    tz = ZoneInfo(current_app.config["TIMEZONE"])
    t = now()
    if b["status"] == "pending":
        target, label = b["payment_deadline"], "Pay before deadline"
    elif b["status"] == "confirmed":
        target, label = datetime.combine(b["departure_date"], time.min), "Departs in"
    else:
        return None
    secs = (target - t).total_seconds()
    return {
        "label": label,
        "target": target.replace(tzinfo=tz).isoformat(),
        "text": _fmt_remaining(secs) if secs > 0 else ("Deadline passed" if b["status"] == "pending" else "Departed"),
        "overdue": secs <= 0,
        "urgent": b["status"] == "pending" and 0 < secs < 6 * 3600,
    }


def expire_overdue():
    """Lazy expiry: pending bookings past their payment deadline are cancelled, which frees their seats."""
    execute(
        "UPDATE bookings SET status_id = (SELECT status_id FROM booking_statuses WHERE name = 'cancelled'), "
        "cancel_reason = 'Payment deadline passed', updated_at = %s "
        "WHERE status_id = (SELECT status_id FROM booking_statuses WHERE name = 'pending') "
        "AND payment_deadline < %s",
        (now(), now()),
    )


def parse_passenger(form, today):
    """Validate one passenger form -> (clean dict, errors dict)."""
    out, errors = {}, {}
    for key, fn in (
        ("full_name", lambda: v.person_name(form.get("full_name"))),
        ("birth_date", lambda: v.birth_date(form.get("birth_date"), today)),
        ("nationality", lambda: v.nationality(form.get("nationality"))),
        ("passport_no", lambda: v.passport(form.get("passport_no"))),
        ("dietary_notes", lambda: v.text(form.get("dietary_notes"), "Dietary notes", max_len=200, required=False)),
    ):
        try:
            out[key] = fn()
        except v.ValidationError as e:
            errors[key] = str(e)
    return out, errors


def change_status(booking_id, to, actor, today):
    """Apply a status transition with role rules. Returns (ok, message)."""
    with transaction():
        b = q_one(
            "SELECT b.booking_id, b.user_id, st.name AS status, b.slot_id FROM bookings b "
            "JOIN booking_statuses st ON st.status_id = b.status_id WHERE b.booking_id = %s FOR UPDATE",
            (booking_id,))
        if b is None:
            return False, "Booking not found."
        cur = b["status"]
        if actor["role"] == "customer":
            if b["user_id"] != actor["user_id"]:
                return False, "Booking not found."
            if not (cur == "pending" and to == "cancelled"):
                return False, "Only unpaid (pending) bookings can be cancelled online. Please contact us for other changes."
            reason = "Cancelled by customer"
        else:
            if to not in TRANSITIONS.get(cur, set()):
                return False, f"A {cur} booking cannot be changed to {to}."
            if to == "completed":
                dep = q_one("SELECT departure_date FROM package_slots WHERE slot_id = %s", (b["slot_id"],))
                if dep["departure_date"] > today:
                    return False, "A booking can only be completed on or after its departure date."
            reason = "Cancelled by director" if to == "cancelled" else None
        n, _ = execute(
            "UPDATE bookings SET status_id = (SELECT status_id FROM booking_statuses WHERE name = %s), "
            "cancel_reason = %s, updated_at = %s "
            "WHERE booking_id = %s AND status_id = (SELECT status_id FROM booking_statuses WHERE name = %s)",
            (to, reason, now(), booking_id, cur))
        if n != 1:
            return False, "The booking was changed by someone else. Please refresh."
        audit(actor["user_id"], "status_change", "booking", booking_id, f"{cur} -> {to}")
    return True, f"Booking is now {to}."

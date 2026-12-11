"""Public pages + Customer portal: catalog, booking, my bookings, passengers, invoice."""
import secrets
from datetime import timedelta
from decimal import Decimal

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for)
from mysql.connector import errors as dberr

import services as svc
import validators as v
from db import audit, execute, now, q_all, q_one, today, transaction
from security import role_required

main = Blueprint("main", __name__)
bp = Blueprint("customer", __name__)

REF_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


# ---------------------------------------------------------------- public pages
@main.route("/")
def home():
    nations = q_all(
        "SELECT n.slug, n.name, n.accent_color, p.package_id, p.title, p.price_per_person, p.image_file "
        "FROM packages p JOIN nations n ON n.nation_id = p.nation_id WHERE p.is_active = 1 "
        "ORDER BY n.nation_id, p.package_id")
    faqs = q_all("SELECT question, answer FROM faqs ORDER BY sort_order, faq_id")
    return render_template("home.html", cards=nations, faqs=faqs)


@main.route("/nations/<slug>")
def nation(slug):
    if not slug.isalpha() or len(slug) > 40:
        abort(404)
    return redirect(url_for("customer.catalog", nation=slug))


# ---------------------------------------------------------------- catalog
def _catalog_filters(args):
    f, errors = {}, {}
    f["q"] = v.search_term(args.get("q"))
    slug = (args.get("nation") or "").strip()
    f["nation"] = slug if slug.isalpha() and len(slug) <= 40 else None
    for key, label, fn in (
        ("max_price", "Max price", lambda s: v.money(s, "Max price")),
        ("max_days", "Max days", lambda s: v.integer(s, "Max days", 1, 30)),
        ("date_from", "From date", lambda s: v.iso_date(s, "From date")),
        ("date_to", "To date", lambda s: v.iso_date(s, "To date")),
    ):
        raw = (args.get(key) or "").strip()
        f[key] = None
        if raw:
            try:
                f[key] = fn(raw)
            except v.ValidationError as e:
                errors[key] = str(e)
    if f["date_from"] and f["date_to"] and f["date_from"] > f["date_to"]:
        errors["date_to"] = "To date must be after From date."
    f["available_only"] = args.get("available_only") == "1"
    f["sort"] = v.filter_choice(args.get("sort"), {"price_asc", "price_desc", "days_asc", "soonest"}) or "soonest"
    return f, errors


@bp.route("/packages")
def catalog():
    f, errors = _catalog_filters(request.args)
    if errors:
        f.update({"max_price": None, "max_days": None, "date_from": None, "date_to": None})
    first_bookable = today() + timedelta(days=1)
    needs_slot = 1 if (f["available_only"] or f["date_from"] or f["date_to"]) else 0
    like = v.like_pattern(f["q"])
    rows = q_all(
        "SELECT p.package_id, p.title, p.description, p.price_per_person, p.days, p.nights, p.image_file, "
        "n.slug AS nation_slug, n.name AS nation_name, "
        "(SELECT MIN(a.departure_date) FROM v_slot_availability a WHERE a.package_id = p.package_id "
        "  AND a.is_open = 1 AND a.seats_left > 0 AND a.departure_date >= %s) AS next_departure, "
        "(SELECT COUNT(*) FROM v_slot_availability a WHERE a.package_id = p.package_id "
        "  AND a.is_open = 1 AND a.seats_left > 0 AND a.departure_date >= %s) AS open_slots "
        "FROM packages p JOIN nations n ON n.nation_id = p.nation_id "
        "WHERE p.is_active = 1 "
        "AND (%s IS NULL OR n.slug = %s) "
        "AND (%s IS NULL OR p.price_per_person <= %s) "
        "AND (%s IS NULL OR p.days <= %s) "
        "AND (%s IS NULL OR p.title LIKE %s OR p.description LIKE %s OR n.name LIKE %s) "
        "AND (%s = 0 OR EXISTS (SELECT 1 FROM v_slot_availability a WHERE a.package_id = p.package_id "
        "  AND a.is_open = 1 AND a.seats_left > 0 AND a.departure_date >= %s "
        "  AND (%s IS NULL OR a.departure_date >= %s) AND (%s IS NULL OR a.departure_date <= %s)))",
        (first_bookable, first_bookable,
         f["nation"], f["nation"], f["max_price"], f["max_price"], f["max_days"], f["max_days"],
         f["q"], like, like, like,
         needs_slot, first_bookable, f["date_from"], f["date_from"], f["date_to"], f["date_to"]),
    )
    far = today() + timedelta(days=36500)
    keys = {
        "price_asc": lambda r: (r["price_per_person"], r["package_id"]),
        "price_desc": lambda r: (-r["price_per_person"], r["package_id"]),
        "days_asc": lambda r: (r["days"], r["package_id"]),
        "soonest": lambda r: (r["next_departure"] or far, r["package_id"]),
    }
    rows.sort(key=keys[f["sort"]])
    nations = q_all("SELECT slug, name FROM nations ORDER BY nation_id")
    return render_template("customer/catalog.html", packages=rows, f=f, errors=errors, nations=nations), 200


def _package_page_data(package_id):
    p = q_one(
        "SELECT p.package_id, p.title, p.description, p.price_per_person, p.days, p.nights, p.image_file, "
        "n.slug AS nation_slug, n.name AS nation_name, n.eyebrow "
        "FROM packages p JOIN nations n ON n.nation_id = p.nation_id WHERE p.package_id = %s AND p.is_active = 1",
        (package_id,))
    if p is None:
        abort(404)
    data = {
        "p": p,
        "stops": q_all("SELECT name FROM package_stops WHERE package_id = %s ORDER BY stop_order", (package_id,)),
        "days": q_all("SELECT day_number, title, description, image_file FROM itinerary_days "
                      "WHERE package_id = %s ORDER BY day_number", (package_id,)),
        "slots": q_all("SELECT slot_id, departure_date, capacity, seats_left, is_open FROM v_slot_availability "
                       "WHERE package_id = %s AND departure_date >= %s ORDER BY departure_date",
                       (package_id, today() + timedelta(days=1))),
        "addons": q_all("SELECT addon_id, name, description, price, pricing_type FROM addons "
                        "WHERE is_active = 1 ORDER BY addon_id"),
    }
    return data


@bp.route("/packages/<int:package_id>")
def package_detail(package_id):
    return render_template("customer/package.html", form={}, errors={}, **_package_page_data(package_id))


@bp.route("/packages/<int:package_id>/book", methods=["POST"])
@role_required("customer")
def book(package_id):
    data = _package_page_data(package_id)
    f = request.form
    errors, form = {}, {"slot_id": f.get("slot_id", ""), "travelers": f.get("travelers", ""),
                        "addons": f.getlist("addon")}
    slot_id = travelers = None
    try:
        slot_id = v.integer(f.get("slot_id"), "Departure", 1, 2**31 - 1)
    except v.ValidationError:
        errors["slot_id"] = "Please choose a departure date."
    try:
        travelers = v.integer(f.get("travelers"), "Travelers", 1, 10)
    except v.ValidationError as e:
        errors["travelers"] = str(e)
    addon_ids = []
    for raw in f.getlist("addon")[:20]:
        try:
            aid = v.integer(raw, "Add-on", 1, 2**31 - 1)
        except v.ValidationError:
            errors["addons"] = "Invalid add-on selected."
            break
        if aid not in addon_ids:
            addon_ids.append(aid)
    if not errors:
        try:
            booking_id = _create_booking(g.user["user_id"], package_id, slot_id, travelers, addon_ids)
        except v.ValidationError as e:
            errors["form"] = str(e)
        else:
            flash("Booking submitted! Your invoice has been issued - please settle it before the deadline.", "success")
            return redirect(url_for("customer.booking_detail", booking_id=booking_id))
    return render_template("customer/package.html", form=form, errors=errors, **data), 400


def _create_booking(user_id, package_id, slot_id, travelers, addon_ids):
    cfg = current_app.config
    with transaction():
        # Lock the slot row so concurrent bookings cannot oversell seats.
        slot = q_one("SELECT slot_id, departure_date, is_open FROM package_slots "
                     "WHERE slot_id = %s AND package_id = %s FOR UPDATE", (slot_id, package_id))
        if slot is None:
            raise v.ValidationError("That departure does not exist for this package.")
        pkg = q_one("SELECT title, price_per_person FROM packages WHERE package_id = %s AND is_active = 1", (package_id,))
        if pkg is None:
            raise v.ValidationError("This package is not available.")
        if not slot["is_open"] or slot["departure_date"] < today() + timedelta(days=1):
            raise v.ValidationError("That departure is closed for booking.")
        avail = q_one("SELECT seats_left FROM v_slot_availability WHERE slot_id = %s", (slot_id,))
        if avail["seats_left"] < travelers:
            raise v.ValidationError(
                "Sorry, only %d seat(s) left on that departure." % max(avail["seats_left"], 0))
        lines = [("%s - package fare" % pkg["title"], None, travelers, pkg["price_per_person"])]
        for aid in addon_ids:
            a = q_one("SELECT addon_id, name, price, pricing_type FROM addons WHERE addon_id = %s AND is_active = 1", (aid,))
            if a is None:
                raise v.ValidationError("An add-on you selected is no longer available.")
            qty = travelers if a["pricing_type"] == "per_person" else 1
            lines.append((a["name"], a["addon_id"], qty, a["price"]))
        t = now()
        deadline = t + timedelta(hours=cfg["PAYMENT_WINDOW_HOURS"])
        booking_id = None
        for _ in range(8):
            ref = "CP-" + "".join(secrets.choice(REF_ALPHABET) for _ in range(6))
            try:
                _, booking_id = execute(
                    "INSERT INTO bookings (reference, user_id, slot_id, travelers, unit_price, status_id, "
                    "payment_deadline, created_at, updated_at) VALUES "
                    "(%s, %s, %s, %s, %s, (SELECT status_id FROM booking_statuses WHERE name = 'pending'), %s, %s, %s)",
                    (ref, user_id, slot_id, travelers, pkg["price_per_person"], deadline, t, t))
                break
            except dberr.IntegrityError as e:
                if "reference" not in str(e).lower() and "for key" not in str(e).lower():
                    raise
        if booking_id is None:
            raise v.ValidationError("Could not generate a booking reference. Please try again.")
        for desc, aid, qty, price in lines:
            execute("INSERT INTO booking_items (booking_id, addon_id, description, quantity, unit_price) "
                    "VALUES (%s, %s, %s, %s, %s)", (booking_id, aid, desc, qty, price))
        execute("INSERT INTO invoices (booking_id, invoice_number, issued_at, due_at) VALUES (%s, %s, %s, %s)",
                (booking_id, "INV-%d-%06d" % (t.year, booking_id), t, deadline))
        audit(user_id, "create", "booking", booking_id, ref)
    return booking_id


# ---------------------------------------------------------------- my bookings
@bp.route("/bookings")
@role_required("customer")
def my_bookings():
    status = v.filter_choice(request.args.get("status"), set(svc.STATUSES))
    rows = q_all(
        "SELECT b.booking_id, b.reference, b.travelers, b.payment_deadline, st.name AS status, "
        "s.departure_date, p.title, n.name AS nation_name, n.slug AS nation_slug, "
        "t.total_amount, i.invoice_number, "
        "(SELECT COUNT(*) FROM passengers x WHERE x.booking_id = b.booking_id) AS passenger_count "
        "FROM bookings b JOIN booking_statuses st ON st.status_id = b.status_id "
        "JOIN package_slots s ON s.slot_id = b.slot_id JOIN packages p ON p.package_id = s.package_id "
        "JOIN nations n ON n.nation_id = p.nation_id JOIN v_booking_totals t ON t.booking_id = b.booking_id "
        "LEFT JOIN invoices i ON i.booking_id = b.booking_id "
        "WHERE b.user_id = %s AND (%s IS NULL OR st.name = %s) "
        "ORDER BY b.created_at DESC, b.booking_id DESC",
        (g.user["user_id"], status, status))
    for r in rows:
        r["countdown"] = svc.countdown(r)
    return render_template("customer/bookings.html", bookings=rows, status=status, statuses=svc.STATUSES)


def _own_booking_or_404(booking_id):
    b = svc.load_booking(booking_id, g.user["user_id"])
    if b is None:
        abort(404)
    return b


def _booking_page(b, errors=None, form=None, edit_id=None, code=200):
    return render_template(
        "customer/booking.html", b=b, items=svc.booking_items(b["booking_id"]),
        passengers=svc.booking_passengers(b["booking_id"]), cd=svc.countdown(b),
        errors=errors or {}, form=form or {}, edit_id=edit_id,
        can_edit=b["status"] in svc.PASSENGER_EDITABLE), code


@bp.route("/bookings/<int:booking_id>")
@role_required("customer")
def booking_detail(booking_id):
    b = _own_booking_or_404(booking_id)
    return _booking_page(b, edit_id=request.args.get("edit", type=int))


@bp.route("/bookings/<int:booking_id>/invoice")
@role_required("customer")
def invoice(booking_id):
    b = _own_booking_or_404(booking_id)
    return render_template("customer/invoice.html", b=b, items=svc.booking_items(booking_id))


@bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@role_required("customer")
def cancel(booking_id):
    _own_booking_or_404(booking_id)
    ok, msg = svc.change_status(booking_id, "cancelled", g.user, today())
    flash(msg if not ok else "Your booking was cancelled and the seats were released.", "success" if ok else "error")
    return redirect(url_for("customer.booking_detail", booking_id=booking_id))


@bp.route("/bookings/<int:booking_id>/passengers", methods=["POST"])
@role_required("customer")
def passenger_add(booking_id):
    b = _own_booking_or_404(booking_id)
    if b["status"] not in svc.PASSENGER_EDITABLE:
        flash("Passengers can no longer be changed on this booking.", "error")
        return redirect(url_for("customer.booking_detail", booking_id=booking_id))
    data, errors = svc.parse_passenger(request.form, today())
    if not errors:
        with transaction():
            # lock the booking row so two simultaneous requests cannot exceed the traveler count
            q_one("SELECT booking_id FROM bookings WHERE booking_id = %s FOR UPDATE", (booking_id,))
            count = q_one("SELECT COUNT(*) AS c FROM passengers WHERE booking_id = %s", (booking_id,))["c"]
            if count >= b["travelers"]:
                errors["form"] = "The passenger list is already full (%d of %d)." % (count, b["travelers"])
            else:
                execute("INSERT INTO passengers (booking_id, full_name, birth_date, nationality, passport_no, dietary_notes) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (booking_id, data["full_name"], data["birth_date"], data["nationality"],
                         data["passport_no"], data["dietary_notes"]))
    if errors:
        return _booking_page(b, errors, {k: request.form.get(k, "") for k in request.form if k != "csrf_token"}, code=400)
    flash("Passenger added to the manifest.", "success")
    return redirect(url_for("customer.booking_detail", booking_id=booking_id))


@bp.route("/bookings/<int:booking_id>/passengers/<int:passenger_id>", methods=["POST"])
@role_required("customer")
def passenger_update(booking_id, passenger_id):
    b = _own_booking_or_404(booking_id)
    if b["status"] not in svc.PASSENGER_EDITABLE:
        flash("Passengers can no longer be changed on this booking.", "error")
        return redirect(url_for("customer.booking_detail", booking_id=booking_id))
    if q_one("SELECT passenger_id FROM passengers WHERE passenger_id = %s AND booking_id = %s",
             (passenger_id, booking_id)) is None:
        abort(404)
    data, errors = svc.parse_passenger(request.form, today())
    if errors:
        form = {k: request.form.get(k, "") for k in request.form if k != "csrf_token"}
        return _booking_page(b, errors, form, edit_id=passenger_id, code=400)
    execute("UPDATE passengers SET full_name = %s, birth_date = %s, nationality = %s, passport_no = %s, "
            "dietary_notes = %s WHERE passenger_id = %s AND booking_id = %s",
            (data["full_name"], data["birth_date"], data["nationality"], data["passport_no"],
             data["dietary_notes"], passenger_id, booking_id))
    flash("Passenger details updated.", "success")
    return redirect(url_for("customer.booking_detail", booking_id=booking_id))

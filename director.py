"""Director/Administrator portal: KPIs, booking queue, package + slot CRUD, passenger management."""
import math
from datetime import timedelta

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from mysql.connector import errors as dberr

import services as svc
import validators as v
from auth import attempt_login, start_session
from db import audit, execute, now, q_all, q_one, today, transaction
from security import role_required, safe_next

bp = Blueprint("director", __name__, url_prefix="/director")
PAGE = 10


def _page_arg():
    try:
        return max(1, min(int(request.args.get("page", "1")), 100000))
    except ValueError:
        return 1


# ---------------------------------------------------------------- login
@bp.route("/login", methods=["GET", "POST"])
def login():
    nxt = safe_next(request.values.get("next"), "")
    if g.user is not None and g.user["role"] == "director":
        return redirect(safe_next(nxt, url_for("director.dashboard")))
    error, email = None, ""
    if request.method == "POST":
        email = (request.form.get("email") or "")[:150]
        uid, error = attempt_login(email, request.form.get("password"), "director")
        if uid:
            start_session(uid)
            flash("Signed in to the Director portal.", "success")
            return redirect(safe_next(nxt, url_for("director.dashboard")))
    return render_template("auth/login.html", error=error, email=email, next=nxt, director=True), (401 if error else 200)


# ---------------------------------------------------------------- dashboard + queue
def _queue_filters(args):
    f = {
        "q": v.search_term(args.get("q")),
        "status": v.filter_choice(args.get("status"), set(svc.STATUSES)),
        "sort": v.filter_choice(args.get("sort"), {"newest", "departure"}) or "newest",
        "package": None, "date_from": None, "date_to": None,
    }
    errors = {}
    raw = (args.get("package") or "").strip()
    if raw:
        try:
            f["package"] = v.integer(raw, "Package", 1, 2**31 - 1)
        except v.ValidationError as e:
            errors["package"] = str(e)
    for key, label in (("date_from", "From date"), ("date_to", "To date")):
        raw = (args.get(key) or "").strip()
        if raw:
            try:
                f[key] = v.iso_date(raw, label)
            except v.ValidationError as e:
                errors[key] = str(e)
    return f, errors


def _queue_params(f):
    like = v.like_pattern(f["q"])
    return (f["status"], f["status"], f["package"], f["package"],
            f["q"], like, like, like, like, like,
            f["date_from"], f["date_from"], f["date_to"], f["date_to"])


@bp.route("/")
@role_required("director")
def dashboard():
    k = q_one(
        "SELECT (SELECT COUNT(*) FROM bookings) AS total_bookings, "
        "(SELECT COUNT(*) FROM bookings b JOIN booking_statuses s ON s.status_id = b.status_id WHERE s.name = 'pending') AS pending, "
        "(SELECT COUNT(*) FROM bookings b JOIN booking_statuses s ON s.status_id = b.status_id WHERE s.name = 'confirmed') AS confirmed, "
        "(SELECT COUNT(*) FROM packages WHERE is_active = 1) AS active_packages, "
        "(SELECT COALESCE(SUM(t.total_amount), 0) FROM bookings b JOIN booking_statuses s ON s.status_id = b.status_id "
        " JOIN v_booking_totals t ON t.booking_id = b.booking_id WHERE s.name IN ('confirmed', 'completed')) AS revenue")
    f, errors = _queue_filters(request.args)
    if errors:
        f.update({"package": None, "date_from": None, "date_to": None})
    params = _queue_params(f)
    total = q_one(
        "SELECT COUNT(*) AS c FROM bookings b JOIN users u ON u.user_id = b.user_id "
        "JOIN package_slots s ON s.slot_id = b.slot_id JOIN packages p ON p.package_id = s.package_id "
        "JOIN booking_statuses st ON st.status_id = b.status_id LEFT JOIN invoices i ON i.booking_id = b.booking_id "
        "WHERE (%s IS NULL OR st.name = %s) AND (%s IS NULL OR p.package_id = %s) "
        "AND (%s IS NULL OR b.reference LIKE %s OR u.full_name LIKE %s OR u.email LIKE %s "
        "     OR i.invoice_number LIKE %s OR p.title LIKE %s) "
        "AND (%s IS NULL OR s.departure_date >= %s) AND (%s IS NULL OR s.departure_date <= %s)",
        params)["c"]
    pages = max(1, math.ceil(total / PAGE))
    page = min(_page_arg(), pages)
    rows = q_all(
        "SELECT b.booking_id, b.reference, b.travelers, b.payment_deadline, b.created_at, st.name AS status, "
        "u.full_name, u.email, p.title, n.name AS nation_name, n.slug AS nation_slug, s.departure_date, "
        "t.total_amount, i.invoice_number, "
        "(SELECT COUNT(*) FROM passengers x WHERE x.booking_id = b.booking_id) AS passenger_count "
        "FROM bookings b JOIN users u ON u.user_id = b.user_id "
        "JOIN package_slots s ON s.slot_id = b.slot_id JOIN packages p ON p.package_id = s.package_id "
        "JOIN nations n ON n.nation_id = p.nation_id JOIN booking_statuses st ON st.status_id = b.status_id "
        "JOIN v_booking_totals t ON t.booking_id = b.booking_id LEFT JOIN invoices i ON i.booking_id = b.booking_id "
        "WHERE (%s IS NULL OR st.name = %s) AND (%s IS NULL OR p.package_id = %s) "
        "AND (%s IS NULL OR b.reference LIKE %s OR u.full_name LIKE %s OR u.email LIKE %s "
        "     OR i.invoice_number LIKE %s OR p.title LIKE %s) "
        "AND (%s IS NULL OR s.departure_date >= %s) AND (%s IS NULL OR s.departure_date <= %s) "
        "ORDER BY CASE WHEN %s = 'departure' THEN s.departure_date END ASC, b.created_at DESC, b.booking_id DESC "
        "LIMIT %s OFFSET %s",
        params + (f["sort"], PAGE, (page - 1) * PAGE))
    packages = q_all("SELECT package_id, title FROM packages ORDER BY title")
    activity = q_all(
        "SELECT a.action, a.entity, a.entity_id, a.detail, a.created_at, u.full_name FROM audit_log a "
        "LEFT JOIN users u ON u.user_id = a.user_id ORDER BY a.audit_id DESC LIMIT 6")
    return render_template("director/dashboard.html", k=k, rows=rows, f=f, errors=errors, page=page, pages=pages,
                           total=total, packages=packages, statuses=svc.STATUSES, activity=activity,
                           transitions=svc.TRANSITIONS)


@bp.route("/bookings/<int:booking_id>")
@role_required("director")
def booking_view(booking_id):
    b = svc.load_booking(booking_id)
    if b is None:
        abort(404)
    return render_template("director/booking.html", b=b, items=svc.booking_items(booking_id),
                           passengers=svc.booking_passengers(booking_id), cd=svc.countdown(b),
                           transitions=svc.TRANSITIONS)


@bp.route("/bookings/<int:booking_id>/status", methods=["POST"])
@role_required("director")
def booking_status(booking_id):
    try:
        to = v.choice(request.form.get("to"), set(svc.STATUSES), "Status", required=True)
    except v.ValidationError:
        abort(400, "Invalid status.")
    ok, msg = svc.change_status(booking_id, to, g.user, today())
    flash(msg, "success" if ok else "error")
    return redirect(safe_next(request.form.get("next"), url_for("director.booking_view", booking_id=booking_id)))


# ---------------------------------------------------------------- packages
def _parse_package(form):
    out, errors = {}, {}

    def run(key, fn):
        try:
            out[key] = fn()
        except v.ValidationError as e:
            errors[key] = str(e)

    run("nation_id", lambda: v.integer(form.get("nation_id"), "Nation", 1, 2**31 - 1))
    run("title", lambda: v.text(form.get("title"), "Title", 3, 150))
    run("description", lambda: v.text(form.get("description"), "Description", 10, 2000, multiline=True))
    run("price", lambda: v.money(form.get("price_per_person"), "Price per person", hi=v.Decimal("500000")))
    run("days", lambda: v.integer(form.get("days"), "Days", 1, 30))
    run("nights", lambda: v.integer(form.get("nights"), "Nights", 0, 30))
    run("image_file", lambda: v.image_file(form.get("image_file")))
    out["is_active"] = 1 if form.get("is_active") == "1" else 0
    if "days" in out and "nights" in out and out["nights"] > out["days"]:
        errors["nights"] = "Nights cannot be more than days."
    stops = []
    for line in (form.get("stops") or "").splitlines():
        line = " ".join(line.split())
        if line:
            stops.append(line)
    if len(stops) > 10:
        errors["stops"] = "At most 10 stops."
    for s in stops:
        try:
            v.text(s, "Stop", 2, 120)
        except v.ValidationError as e:
            errors["stops"] = str(e)
    out["stops"] = stops
    if "nation_id" in out and q_one("SELECT nation_id FROM nations WHERE nation_id = %s", (out["nation_id"],)) is None:
        errors["nation_id"] = "Choose a valid nation."
    return out, errors


def _save_stops(package_id, stops):
    execute("DELETE FROM package_stops WHERE package_id = %s", (package_id,))
    for i, name in enumerate(stops, 1):
        execute("INSERT INTO package_stops (package_id, stop_order, name) VALUES (%s, %s, %s)", (package_id, i, name))


def _package_form_page(package=None, form=None, errors=None, code=200):
    nations = q_all("SELECT nation_id, name FROM nations ORDER BY nation_id")
    return render_template("director/package_form.html", package=package, form=form or {}, errors=errors or {},
                           nations=nations), code


@bp.route("/packages")
@role_required("director")
def packages():
    q = v.search_term(request.args.get("q"))
    like = v.like_pattern(q)
    rows = q_all(
        "SELECT p.package_id, p.title, p.price_per_person, p.days, p.nights, p.is_active, n.name AS nation_name, "
        "n.slug AS nation_slug, "
        "(SELECT COUNT(*) FROM package_slots s WHERE s.package_id = p.package_id AND s.departure_date >= %s) AS upcoming_slots, "
        "(SELECT COUNT(*) FROM bookings b JOIN package_slots s ON s.slot_id = b.slot_id WHERE s.package_id = p.package_id) AS bookings "
        "FROM packages p JOIN nations n ON n.nation_id = p.nation_id "
        "WHERE (%s IS NULL OR p.title LIKE %s OR n.name LIKE %s) ORDER BY n.nation_id, p.package_id",
        (today(), q, like, like))
    return render_template("director/packages.html", rows=rows, q=q)


@bp.route("/packages/new", methods=["GET", "POST"])
@role_required("director")
def package_new():
    if request.method == "GET":
        return _package_form_page(form={"is_active": "1"})
    data, errors = _parse_package(request.form)
    if errors:
        return _package_form_page(form=request.form, errors=errors, code=400)
    with transaction():
        _, pid = execute(
            "INSERT INTO packages (nation_id, title, description, price_per_person, days, nights, image_file, is_active) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (data["nation_id"], data["title"], data["description"], data["price"], data["days"], data["nights"],
             data["image_file"], data["is_active"]))
        _save_stops(pid, data["stops"])
        audit(g.user["user_id"], "create", "package", pid, data["title"])
    flash("Package created. Now add departure slots for it.", "success")
    return redirect(url_for("director.slots", package_id=pid))


def _get_package(package_id):
    p = q_one("SELECT package_id, nation_id, title, description, price_per_person, days, nights, image_file, is_active "
              "FROM packages WHERE package_id = %s", (package_id,))
    if p is None:
        abort(404)
    return p


@bp.route("/packages/<int:package_id>/edit", methods=["GET", "POST"])
@role_required("director")
def package_edit(package_id):
    p = _get_package(package_id)
    if request.method == "GET":
        stops = q_all("SELECT name FROM package_stops WHERE package_id = %s ORDER BY stop_order", (package_id,))
        form = {"nation_id": str(p["nation_id"]), "title": p["title"], "description": p["description"],
                "price_per_person": str(p["price_per_person"]), "days": str(p["days"]), "nights": str(p["nights"]),
                "image_file": p["image_file"], "is_active": "1" if p["is_active"] else "0",
                "stops": "\n".join(s["name"] for s in stops)}
        return _package_form_page(package=p, form=form)
    data, errors = _parse_package(request.form)
    if errors:
        return _package_form_page(package=p, form=request.form, errors=errors, code=400)
    with transaction():
        execute("UPDATE packages SET nation_id = %s, title = %s, description = %s, price_per_person = %s, days = %s, "
                "nights = %s, image_file = %s, is_active = %s WHERE package_id = %s",
                (data["nation_id"], data["title"], data["description"], data["price"], data["days"], data["nights"],
                 data["image_file"], data["is_active"], package_id))
        _save_stops(package_id, data["stops"])
        audit(g.user["user_id"], "update", "package", package_id, data["title"])
    flash("Package updated. (Existing bookings keep the price they were made at.)", "success")
    return redirect(url_for("director.packages"))


@bp.route("/packages/<int:package_id>/delete", methods=["POST"])
@role_required("director")
def package_delete(package_id):
    p = _get_package(package_id)
    try:
        with transaction():
            execute("DELETE FROM packages WHERE package_id = %s", (package_id,))
            audit(g.user["user_id"], "delete", "package", package_id, p["title"])
    except dberr.IntegrityError:
        flash("This package has bookings, so it cannot be deleted. Mark it inactive instead.", "error")
    else:
        flash("Package deleted.", "success")
    return redirect(url_for("director.packages"))


# ---------------------------------------------------------------- slots
def _slots_page(package, form=None, errors=None, code=200):
    rows = q_all("SELECT slot_id, departure_date, capacity, is_open, seats_taken, seats_left "
                 "FROM v_slot_availability WHERE package_id = %s ORDER BY departure_date", (package["package_id"],))
    return render_template("director/slots.html", p=package, slots=rows, form=form or {}, errors=errors or {},
                           today=today()), code


@bp.route("/packages/<int:package_id>/slots", methods=["GET", "POST"])
@role_required("director")
def slots(package_id):
    p = _get_package(package_id)
    if request.method == "GET":
        return _slots_page(p)
    errors = {}
    dep = cap = None
    try:
        dep = v.future_date(request.form.get("departure_date"), today(), "Departure date")
    except v.ValidationError as e:
        errors["departure_date"] = str(e)
    try:
        cap = v.integer(request.form.get("capacity"), "Capacity", 1, 500)
    except v.ValidationError as e:
        errors["capacity"] = str(e)
    if not errors:
        try:
            _, sid = execute("INSERT INTO package_slots (package_id, departure_date, capacity, is_open) VALUES (%s, %s, %s, %s)",
                             (package_id, dep, cap, 1 if request.form.get("is_open") == "1" else 0))
            audit(g.user["user_id"], "create", "slot", sid, "%s x%d" % (dep, cap))
        except dberr.IntegrityError:
            errors["departure_date"] = "This package already has a slot on that date."
    if errors:
        return _slots_page(p, request.form, errors, 400)
    flash("Slot added.", "success")
    return redirect(url_for("director.slots", package_id=package_id))


def _get_slot(slot_id):
    s = q_one("SELECT slot_id, package_id, departure_date FROM package_slots WHERE slot_id = %s", (slot_id,))
    if s is None:
        abort(404)
    return s


@bp.route("/slots/<int:slot_id>/update", methods=["POST"])
@role_required("director")
def slot_update(slot_id):
    s = _get_slot(slot_id)
    back = redirect(url_for("director.slots", package_id=s["package_id"]))
    try:
        cap = v.integer(request.form.get("capacity"), "Capacity", 1, 500)
        raw_date = (request.form.get("departure_date") or "").strip()
        new_date = s["departure_date"] if raw_date == s["departure_date"].isoformat() \
            else v.future_date(raw_date, today(), "Departure date")
    except v.ValidationError as e:
        flash(str(e), "error")
        return back
    is_open = 1 if request.form.get("is_open") == "1" else 0
    try:
        with transaction():
            q_one("SELECT slot_id FROM package_slots WHERE slot_id = %s FOR UPDATE", (slot_id,))
            taken = q_one("SELECT seats_taken FROM v_slot_availability WHERE slot_id = %s", (slot_id,))["seats_taken"]
            if cap < taken:
                flash("Capacity cannot be lower than the %d seat(s) already booked." % taken, "error")
                return back
            if new_date != s["departure_date"] and taken > 0:
                flash("The date cannot be changed while seats are booked on this slot.", "error")
                return back
            execute("UPDATE package_slots SET departure_date = %s, capacity = %s, is_open = %s WHERE slot_id = %s",
                    (new_date, cap, is_open, slot_id))
            audit(g.user["user_id"], "update", "slot", slot_id, "%s cap %d open %d" % (new_date, cap, is_open))
    except dberr.IntegrityError:
        flash("This package already has a slot on that date.", "error")
        return back
    flash("Slot updated.", "success")
    return back


@bp.route("/slots/<int:slot_id>/delete", methods=["POST"])
@role_required("director")
def slot_delete(slot_id):
    s = _get_slot(slot_id)
    try:
        with transaction():
            execute("DELETE FROM package_slots WHERE slot_id = %s", (slot_id,))
            audit(g.user["user_id"], "delete", "slot", slot_id, str(s["departure_date"]))
    except dberr.IntegrityError:
        flash("This slot has bookings and cannot be deleted. Close it instead.", "error")
    else:
        flash("Slot deleted.", "success")
    return redirect(url_for("director.slots", package_id=s["package_id"]))


# ---------------------------------------------------------------- passengers
@bp.route("/passengers")
@role_required("director")
def passengers():
    q = v.search_term(request.args.get("q"))
    like = v.like_pattern(q)
    ref = v.reference(request.args.get("booking") or "")
    total = q_one(
        "SELECT COUNT(*) AS c FROM passengers x JOIN bookings b ON b.booking_id = x.booking_id "
        "WHERE (%s IS NULL OR x.full_name LIKE %s OR x.passport_no LIKE %s OR x.nationality LIKE %s) "
        "AND (%s IS NULL OR b.reference = %s)", (q, like, like, like, ref, ref))["c"]
    pages = max(1, math.ceil(total / 15))
    page = min(_page_arg(), pages)
    rows = q_all(
        "SELECT x.passenger_id, x.full_name, x.birth_date, x.nationality, x.passport_no, x.dietary_notes, "
        "b.booking_id, b.reference, s.departure_date, p.title, st.name AS status "
        "FROM passengers x JOIN bookings b ON b.booking_id = x.booking_id "
        "JOIN booking_statuses st ON st.status_id = b.status_id "
        "JOIN package_slots s ON s.slot_id = b.slot_id JOIN packages p ON p.package_id = s.package_id "
        "WHERE (%s IS NULL OR x.full_name LIKE %s OR x.passport_no LIKE %s OR x.nationality LIKE %s) "
        "AND (%s IS NULL OR b.reference = %s) "
        "ORDER BY s.departure_date, b.booking_id, x.passenger_id LIMIT %s OFFSET %s",
        (q, like, like, like, ref, ref, 15, (page - 1) * 15))
    return render_template("director/passengers.html", rows=rows, q=q, booking=ref, page=page, pages=pages, total=total)


def _get_passenger(pid):
    x = q_one("SELECT x.passenger_id, x.booking_id, x.full_name, x.birth_date, x.nationality, x.passport_no, "
              "x.dietary_notes, b.reference FROM passengers x JOIN bookings b ON b.booking_id = x.booking_id "
              "WHERE x.passenger_id = %s", (pid,))
    if x is None:
        abort(404)
    return x


@bp.route("/passengers/<int:passenger_id>/edit", methods=["GET", "POST"])
@role_required("director")
def passenger_edit(passenger_id):
    x = _get_passenger(passenger_id)
    if request.method == "GET":
        form = {"full_name": x["full_name"], "birth_date": x["birth_date"].isoformat(), "nationality": x["nationality"],
                "passport_no": x["passport_no"] or "", "dietary_notes": x["dietary_notes"] or ""}
        return render_template("director/passenger_form.html", x=x, form=form, errors={})
    data, errors = svc.parse_passenger(request.form, today())
    if errors:
        return render_template("director/passenger_form.html", x=x, form=request.form, errors=errors), 400
    execute("UPDATE passengers SET full_name = %s, birth_date = %s, nationality = %s, passport_no = %s, "
            "dietary_notes = %s WHERE passenger_id = %s",
            (data["full_name"], data["birth_date"], data["nationality"], data["passport_no"], data["dietary_notes"],
             passenger_id))
    audit(g.user["user_id"], "update", "passenger", passenger_id, x["reference"])
    flash("Passenger record updated.", "success")
    return redirect(safe_next(request.form.get("next"), url_for("director.passengers")))


@bp.route("/passengers/<int:passenger_id>/delete", methods=["POST"])
@role_required("director")
def passenger_delete(passenger_id):
    x = _get_passenger(passenger_id)
    execute("DELETE FROM passengers WHERE passenger_id = %s", (passenger_id,))
    audit(g.user["user_id"], "delete", "passenger", passenger_id, x["reference"])
    flash("Passenger record deleted.", "success")
    return redirect(safe_next(request.form.get("next"), url_for("director.passengers")))


# ---------------------------------------------------------------- inquiries (contact modal)
@bp.route("/inquiries")
@role_required("director")
def inquiries():
    status = v.filter_choice(request.args.get("status"), {"new", "handled"})
    kind = v.filter_choice(request.args.get("type"), {"general", "service"})
    q = v.search_term(request.args.get("q"))
    like = v.like_pattern(q)
    params = (status, status, kind, kind, q, like, like, like)
    total = q_one(
        "SELECT COUNT(*) AS c FROM inquiries i "
        "WHERE (%s IS NULL OR i.status = %s) AND (%s IS NULL OR i.inquiry_type = %s) "
        "AND (%s IS NULL OR i.full_name LIKE %s OR i.email LIKE %s OR i.message LIKE %s)", params)["c"]
    pages = max(1, math.ceil(total / PAGE))
    page = min(_page_arg(), pages)
    rows = q_all(
        "SELECT i.inquiry_id, i.inquiry_type, i.service_category, i.service_detail, i.full_name, i.phone, i.email, "
        "i.message, i.status, i.created_at, i.handled_at, u.full_name AS handler "
        "FROM inquiries i LEFT JOIN users u ON u.user_id = i.handled_by "
        "WHERE (%s IS NULL OR i.status = %s) AND (%s IS NULL OR i.inquiry_type = %s) "
        "AND (%s IS NULL OR i.full_name LIKE %s OR i.email LIKE %s OR i.message LIKE %s) "
        "ORDER BY (i.status = 'new') DESC, i.created_at DESC, i.inquiry_id DESC LIMIT %s OFFSET %s",
        params + (PAGE, (page - 1) * PAGE))
    new_count = q_one("SELECT COUNT(*) AS c FROM inquiries WHERE status = 'new'")["c"]
    return render_template("director/inquiries.html", rows=rows, q=q, status=status, kind=kind,
                           page=page, pages=pages, total=total, new_count=new_count)


@bp.route("/inquiries/<int:inquiry_id>/status", methods=["POST"])
@role_required("director")
def inquiry_status(inquiry_id):
    new = v.filter_choice(request.form.get("status"), {"new", "handled"})
    if new is None:
        abort(400, "Invalid status.")
    if q_one("SELECT inquiry_id FROM inquiries WHERE inquiry_id = %s", (inquiry_id,)) is None:
        abort(404)
    if new == "handled":
        execute("UPDATE inquiries SET status = 'handled', handled_at = %s, handled_by = %s WHERE inquiry_id = %s",
                (now(), g.user["user_id"], inquiry_id))
    else:
        execute("UPDATE inquiries SET status = 'new', handled_at = NULL, handled_by = NULL WHERE inquiry_id = %s",
                (inquiry_id,))
    audit(g.user["user_id"], "inquiry_" + new, "inquiry", inquiry_id)
    flash("Inquiry marked as %s." % new, "success")
    return redirect(safe_next(request.form.get("next"), url_for("director.inquiries")))

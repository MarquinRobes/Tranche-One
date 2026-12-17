"""JSON API used by the portal front-end (customer + director)."""
from flask import Blueprint, current_app, jsonify, request

from . import repository as repo
from . import serializers as ser
from . import services, validators as val
from .db import get_db
from .errors import AuthError, RateLimitError, ValidationError
from .security import (csrf_token, current_user, customer_required, director_required,
                       login_required, login_user, logout_user)

bp = Blueprint("api", __name__, url_prefix="/api")


def json_body():
    request.get_data()  # raises 413 first when the body exceeds MAX_CONTENT_LENGTH
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Send a JSON object in the request body.")
    return data


def respond(payload, status=200):
    return jsonify(payload), status


# ----------------------------------------------------------------------- bootstrap
@bp.get("/bootstrap")
def bootstrap():
    """Everything the SPA needs on load, already filtered for the caller's role."""
    db = get_db()
    user = current_user()
    role = user["role"] if user else None
    packages = repo.list_packages(db, active_only=(role != "director"))
    if role == "director":
        bookings, tickets = repo.list_bookings(db), repo.list_tickets(db)
    elif role == "customer":
        bookings = repo.list_bookings(db, user_id=user["id"])
        tickets = repo.list_tickets(db, user_id=user["id"])
    else:
        bookings, tickets = [], []
    return respond({
        "csrfToken": csrf_token(),
        "session": ser.user_out(user) if user else None,
        "packages": ser.packages_out(packages),
        "bookings": [ser.booking_out(b) for b in bookings],
        "tickets": [ser.ticket_out(t) for t in tickets],
    })


# ---------------------------------------------------------------------------- auth
def _client_ip():
    return request.remote_addr or "unknown"


@bp.post("/auth/login")
def login():
    data = json_body()
    email = val.clean_email(data.get("email"))
    password = data.get("password")
    if not isinstance(password, str) or not password or len(password) > 128:
        raise ValidationError("Enter your password.", "password")

    limiter = current_app.extensions["login_limiter"]
    keys = (f"login:{_client_ip()}:{email}", f"login-ip:{_client_ip()}")
    if limiter.is_blocked(keys[0]):
        raise RateLimitError("Too many failed attempts. Please wait 15 minutes and try again.")

    user = services.authenticate(get_db(), email, password)
    if user is None:
        limiter.record(keys[0])
        raise AuthError("Invalid email or password. Please check your credentials or sign up for a new account.")
    limiter.reset(keys[0])
    login_user(user)
    return respond({"session": ser.user_out(user), "csrfToken": csrf_token()})


@bp.post("/auth/signup")
def signup():
    limiter = current_app.extensions["signup_limiter"]
    key = f"signup:{_client_ip()}"
    if limiter.is_blocked(key):
        raise RateLimitError("Too many sign-up attempts. Please try again later.")
    limiter.record(key)
    data = val.clean_signup(json_body())
    user = services.register_customer(data)
    login_user(user)
    return respond({"session": ser.user_out(user), "csrfToken": csrf_token()}, 201)


@bp.post("/auth/logout")
def logout():
    logout_user()
    return respond({"ok": True})


# --------------------------------------------------------------------------- catalog
@bp.get("/packages")
def catalog():
    """Filterable catalog + availability. Customers and visitors only ever see active packages."""
    user = current_user()
    max_price = None
    raw_price = request.args.get("max_price")
    if raw_price not in (None, "", "all"):
        max_price = val.clean_int(raw_price, "Budget", field="max_price", minimum=0, maximum=10_000_000)
    packages = repo.list_packages(
        get_db(),
        active_only=not (user and user["role"] == "director"),
        q=val.clean_search(request.args.get("q", "")),
        max_price=max_price,
        available_only=request.args.get("available") in ("1", "true", "yes", "open"),
    )
    return respond({"packages": [ser.package_out(p) for p in packages]})


@bp.post("/packages")
@director_required
def create_package():
    data = val.clean_package_payload(json_body())
    package = services.create_package(current_user(), data)
    return respond(ser.package_out(package), 201)


@bp.put("/packages/<key>")
@director_required
def update_package(key):
    if not val.PACKAGE_KEY_RE.match(key):
        raise ValidationError("Invalid package.")
    data = val.clean_package_payload(json_body())
    return respond(ser.package_out(services.update_package(current_user(), key, data)))


@bp.delete("/packages/<key>")
@director_required
def delete_package(key):
    if not val.PACKAGE_KEY_RE.match(key):
        raise ValidationError("Invalid package.")
    services.delete_package(current_user(), key)
    return respond({"ok": True})


# -------------------------------------------------------------------------- bookings
@bp.get("/bookings")
@login_required
def list_bookings():
    user = current_user()
    status = request.args.get("status")
    if status not in (None, "", "all"):
        status = val.clean_choice(status, "Status", val.BOOKING_STATUSES, field="status")
    else:
        status = None
    bookings = repo.list_bookings(
        get_db(),
        user_id=None if user["role"] == "director" else user["id"],
        q=val.clean_search(request.args.get("q", "")),
        status=status,
    )
    return respond({"bookings": [ser.booking_out(b) for b in bookings]})


@bp.post("/bookings")
@customer_required
def create_booking():
    payload = val.clean_booking_payload(json_body())
    booking = services.create_booking(current_user(), payload)
    return respond(ser.booking_out(booking), 201)


@bp.patch("/bookings/<booking_id>/passengers")
@customer_required
def update_my_passengers(booking_id):
    updates = val.clean_passenger_updates(json_body())
    booking = services.update_my_passengers(current_user(), booking_id, updates)
    return respond(ser.booking_out(booking))


@bp.patch("/bookings/<booking_id>/status")
@director_required
def update_booking_status(booking_id):
    status = val.clean_choice(json_body().get("status"), "Status", val.BOOKING_STATUSES, field="status")
    return respond(ser.booking_out(services.set_booking_status(current_user(), booking_id, status)))


@bp.patch("/bookings/<booking_id>/passengers/<passenger_id>")
@director_required
def update_passenger(booking_id, passenger_id):
    body = {**json_body(), "id": passenger_id}
    pax = val.clean_passenger(body, require_id=True)
    return respond(ser.booking_out(
        services.update_passenger_as_director(current_user(), booking_id, pax)))


@bp.delete("/bookings/<booking_id>/passengers/<passenger_id>")
@director_required
def delete_passenger(booking_id, passenger_id):
    return respond(services.delete_passenger_as_director(current_user(), booking_id, passenger_id))


# ---------------------------------------------------------------------------- tickets
@bp.post("/tickets")
@customer_required
def create_ticket():
    data = val.clean_ticket_payload(json_body())
    return respond(ser.ticket_out(services.create_ticket(current_user(), data)), 201)


@bp.patch("/tickets/<ticket_id>")
@director_required
def update_ticket(ticket_id):
    data = val.clean_ticket_update(json_body())
    return respond(ser.ticket_out(services.update_ticket(current_user(), ticket_id, data)))


@bp.delete("/tickets/<ticket_id>")
@director_required
def delete_ticket(ticket_id):
    services.delete_ticket(current_user(), ticket_id)
    return respond({"ok": True})


# ------------------------------------------------------------------------------- KPIs
@bp.get("/director/kpis")
@director_required
def kpis():
    return respond(repo.director_kpis(get_db()))

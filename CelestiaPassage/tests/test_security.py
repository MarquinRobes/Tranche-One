"""Authentication, CSRF, role guards, SQL-injection and XSS defences."""
import ast
from pathlib import Path

import pytest

from conftest import DIRECTOR, TRAVELER, Api, booking_payload

SQLI = ["' OR 1=1 --", "'; DROP TABLE users; --", "\" OR \"\"=\"", "1; DELETE FROM bookings",
        "' UNION SELECT password_hash FROM users --"]


# ----------------------------------------------------------------------------- auth
def test_login_success_and_session_payload(anon):
    r = anon.post("/api/auth/login", {"email": "TRAVELER@celestiapassage.com", "password": "traveler123"})
    assert r.status_code == 200
    assert r.get_json()["session"] == {"id": "USR-CUST-01", "name": "Aether Traveler",
                                       "email": "traveler@celestiapassage.com", "role": "customer"}
    assert "password" not in r.get_data(as_text=True)


@pytest.mark.parametrize("email,password", [
    ("traveler@celestiapassage.com", "wrong"), ("nobody@example.com", "traveler123"),
])
def test_login_failure_is_generic(anon, email, password):
    r = anon.post("/api/auth/login", {"email": email, "password": password})
    assert r.status_code == 401
    assert "Invalid email or password" in r.get_json()["error"]


def test_login_lockout_after_repeated_failures(anon):
    for _ in range(5):
        assert anon.post("/api/auth/login", {"email": TRAVELER[0], "password": "bad"}).status_code == 401
    r = anon.post("/api/auth/login", {"email": TRAVELER[0], "password": TRAVELER[1]})
    assert r.status_code == 429


def test_session_cookie_flags_and_rotation(app):
    api = Api(app)
    before = api.csrf
    r = api.post("/api/auth/login", {"email": TRAVELER[0], "password": TRAVELER[1]})
    cookie = r.headers.get("Set-Cookie", "")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert r.get_json()["csrfToken"] != before  # new token after login


def test_logout_clears_session(traveler):
    assert traveler.get("/api/bootstrap").get_json()["session"] is not None
    assert traveler.post("/api/auth/logout").status_code == 200
    traveler.refresh()
    assert traveler.get("/api/bootstrap").get_json()["session"] is None
    assert traveler.get("/api/bookings").status_code == 401


def test_signup_creates_customer_and_logs_in(anon):
    r = anon.post("/api/auth/signup", {"name": "Lumine Traveler", "email": "Lumine@Example.com",
                                       "password": "secret1"})
    assert r.status_code == 201
    assert r.get_json()["session"]["role"] == "customer"
    assert r.get_json()["session"]["email"] == "lumine@example.com"
    anon.csrf = r.get_json()["csrfToken"]
    assert anon.get("/api/bookings").status_code == 200


@pytest.mark.parametrize("body,fragment", [
    ({"name": "Lumine", "email": "bad-email", "password": "secret1"}, "valid email"),
    ({"name": "Lumine", "email": "a@b.co", "password": "123"}, "Password"),
    ({"name": "<script>alert(1)</script>", "email": "a@b.co", "password": "secret1"}, "<"),
    ({"name": "L", "email": "a@b.co", "password": "secret1"}, "at least 2"),
    ({"name": "Lumine", "email": "a@b.co"}, "Password"),
])
def test_signup_validation(anon, body, fragment):
    r = anon.post("/api/auth/signup", body)
    assert r.status_code == 400
    assert fragment in r.get_json()["error"]


def test_signup_duplicate_email_conflict(anon):
    r = anon.post("/api/auth/signup", {"name": "Copy Cat", "email": TRAVELER[0].upper(), "password": "secret1"})
    assert r.status_code == 409


def test_passwords_are_hashed(app):
    import sqlite3
    row = sqlite3.connect(app.config["DATABASE"]).execute(
        "SELECT password_hash FROM users WHERE id = 'USR-CUST-01'").fetchone()
    assert row[0] != "traveler123" and row[0].startswith(("scrypt:", "pbkdf2:"))


# ----------------------------------------------------------------------------- CSRF
def test_post_without_csrf_token_is_rejected(anon):
    r = anon.post("/api/auth/login", {"email": TRAVELER[0], "password": TRAVELER[1]}, csrf=False)
    assert r.status_code == 403


def test_wrong_csrf_token_rejected(traveler):
    traveler.csrf = "forged"
    assert traveler.post("/api/tickets", {}).status_code == 403
    assert traveler.delete("/api/packages/liyue").status_code == 403


def test_form_encoded_cross_site_style_post_rejected(traveler):
    r = traveler.client.post("/api/auth/logout", data="x=1")
    assert r.status_code == 403


# --------------------------------------------------------------------------- roles
def test_anonymous_cannot_use_protected_endpoints(anon):
    assert anon.get("/api/bookings").status_code == 401
    assert anon.post("/api/bookings", booking_payload()).status_code == 401
    assert anon.get("/api/director/kpis").status_code == 401
    assert anon.post("/api/packages", {}).status_code == 401


def test_customer_cannot_use_director_endpoints(traveler):
    assert traveler.get("/api/director/kpis").status_code == 403
    assert traveler.post("/api/packages", {}).status_code == 403
    assert traveler.put("/api/packages/liyue", {}).status_code == 403
    assert traveler.delete("/api/packages/liyue").status_code == 403
    assert traveler.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"}).status_code == 403
    assert traveler.delete("/api/bookings/BK-1001/passengers/PAX-101").status_code == 403
    assert traveler.patch("/api/tickets/TKT-2001", {"status": "Resolved"}).status_code == 403
    assert traveler.delete("/api/tickets/TKT-2001").status_code == 403


def test_director_cannot_book_or_open_tickets(director):
    assert director.post("/api/bookings", booking_payload()).status_code == 403
    assert director.post("/api/tickets", {"kind": "inquiry"}).status_code == 403


def test_customer_data_is_scoped_to_owner(app, traveler):
    other = Api(app)
    other.post("/api/auth/signup", {"name": "Other Person", "email": "other@example.com", "password": "secret1"})
    other.refresh()
    data = other.get("/api/bootstrap").get_json()
    assert data["bookings"] == [] and data["tickets"] == []
    assert len(traveler.get("/api/bootstrap").get_json()["bookings"]) == 1
    # IDOR: another customer cannot edit someone else's booking, and can't tell it exists
    r = other.patch("/api/bookings/BK-1001/passengers", {"passengers": [
        {"id": "PAX-101", "fullName": "Hacker Person", "age": 30, "passportNo": "HACK-123", "dietary": ""}]})
    assert r.status_code == 404


def test_director_page_requires_director(anon, traveler, director):
    assert anon.client.get("/director.html").status_code == 302
    assert traveler.client.get("/director.html").status_code == 302
    assert director.client.get("/director.html").status_code == 200


def test_bootstrap_only_exposes_active_packages_to_customers(director, traveler):
    director.put("/api/packages/liyue", {"nation": "Liyue", "eyebrow": "The Nation of Contracts",
                 "title": "Harbor", "price": 15000, "slots": 5, "duration": "4 Days / 3 Nights",
                 "active": False, "description": "x"})
    assert "liyue" not in traveler.get("/api/bootstrap").get_json()["packages"]
    assert "liyue" in director.get("/api/bootstrap").get_json()["packages"]
    assert traveler.client.get("/liyue.html").status_code == 200  # shell is static; JS redirects home


# ---------------------------------------------------------------------- SQL injection
@pytest.mark.parametrize("payload", SQLI)
def test_sql_injection_in_login_does_nothing(anon, payload):
    r = anon.post("/api/auth/login", {"email": payload, "password": payload})
    assert r.status_code in (400, 401)
    assert anon.get("/api/bootstrap").get_json()["session"] is None


@pytest.mark.parametrize("payload", SQLI)
def test_sql_injection_in_search_filters_is_literal(director, payload):
    for path in ("/api/packages?q=", "/api/bookings?q=", "/api/bookings?status="):
        r = director.get(path + payload)
        assert r.status_code in (200, 400)
    assert director.get("/api/bookings?q=" + payload).get_json()["bookings"] == []
    # database is intact
    assert len(director.get("/api/bookings").get_json()["bookings"]) == 1
    assert director.get("/api/director/kpis").get_json()["totalBookings"] == 1


def test_like_wildcards_are_matched_literally(director):
    assert director.get("/api/bookings?q=%25").get_json()["bookings"] == []
    assert director.get("/api/bookings?q=_").get_json()["bookings"] == []
    assert len(director.get("/api/bookings?q=INV-2026").get_json()["bookings"]) == 1


@pytest.mark.parametrize("payload", SQLI)
def test_sql_text_in_booking_and_ticket_fields_is_inert(traveler, payload):
    assert traveler.post("/api/bookings", booking_payload(package=payload)).status_code == 400
    r = traveler.post("/api/tickets", {"kind": "inquiry", "topic": payload, "message": payload,
                      "name": "Safe Name", "email": "traveler@celestiapassage.com", "phone": "+63 917 555 0142"})
    assert r.status_code == 201 and r.get_json()["topic"] == payload
    assert traveler.get("/api/bootstrap").get_json()["session"] is not None


def test_every_sql_statement_is_parameterised():
    """Static guard: execute() may only receive constant SQL or fixed, allow-listed fragments."""
    allowed_fragments = {"where", "_PACKAGE_COLUMNS", "_placeholders(len(chunk))"}
    root = Path(__file__).resolve().parent.parent / "celestia"
    checked = 0
    for path in root.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("execute", "executemany", "executescript") and node.args):
                continue
            checked += 1
            sql = node.args[0]
            if isinstance(sql, ast.Constant) and isinstance(sql.value, str):
                continue
            if isinstance(sql, ast.Name) and sql.id == "SCHEMA":  # constant DDL in db.py
                continue
            assert isinstance(sql, ast.JoinedStr), f"{path.name}:{node.lineno} builds SQL dynamically"
            for part in sql.values:
                if isinstance(part, ast.FormattedValue):
                    assert ast.unparse(part.value) in allowed_fragments, (
                        f"{path.name}:{node.lineno} interpolates {ast.unparse(part.value)}")
    assert checked > 30  # sanity: the scan really found the SQL calls


# ----------------------------------------------------------------------------- XSS
@pytest.mark.parametrize("field", ["fullName", "passportNo"])
def test_markup_rejected_in_passenger_identity_fields(traveler, field):
    body = booking_payload(travelers=1)
    body["passengers"][0][field] = "<img src=x onerror=alert(1)>"
    assert traveler.post("/api/bookings", body).status_code == 400


def test_markup_rejected_in_short_fields_and_stored_as_data_in_free_text(traveler, director):
    base = {"kind": "inquiry", "name": "Safe Name", "email": "traveler@celestiapassage.com",
            "phone": "+63 917 555 0142", "topic": "Hello", "message": "ok"}
    assert traveler.post("/api/tickets", {**base, "topic": "<script>x</script>"}).status_code == 400
    assert traveler.post("/api/tickets", {**base, "name": "<b>Bob</b>"}).status_code == 400
    # free-text message may contain markup characters; it stays inert JSON data and the UI escapes it
    r = traveler.post("/api/tickets", {**base, "message": "<script>alert(1)</script>"})
    assert r.status_code == 201
    assert r.mimetype == "application/json"
    assert r.headers["X-Content-Type-Options"] == "nosniff"


def test_security_headers_present(anon):
    r = anon.client.get("/")
    csp = r.headers["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "frame-ancestors 'none'" in csp and "object-src 'none'" in csp
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["Referrer-Policy"] == "same-origin"
    assert anon.get("/api/bootstrap").headers["Cache-Control"] == "no-store"


def test_errors_are_json_and_do_not_leak(anon):
    r = anon.get("/api/does-not-exist")
    assert r.status_code == 404 and r.get_json() == {"error": "Not found."}
    assert anon.client.delete("/api/bootstrap", headers={"X-CSRF-Token": anon.csrf}).status_code == 405
    big = anon.client.post("/api/auth/login", data="x" * 70000, headers={"X-CSRF-Token": anon.csrf})
    assert big.status_code == 413
    bad = anon.client.post("/api/auth/login", data="{not json", headers={
        "X-CSRF-Token": anon.csrf, "Content-Type": "application/json"})
    assert bad.status_code == 400 and "Traceback" not in bad.get_data(as_text=True)

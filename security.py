"""CSRF, security headers, session user loading, role guards, safe redirects."""
import hmac
import secrets
from functools import wraps
from urllib.parse import urlparse

from flask import abort, g, redirect, request, session, url_for

from db import q_one

UNSAFE = {"POST", "PUT", "PATCH", "DELETE"}


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def _check_csrf():
    if request.method in UNSAFE:
        sent = request.form.get("csrf_token") or request.headers.get("X-CSRFToken") or ""
        expected = session.get("_csrf", "")
        if not expected or not hmac.compare_digest(sent.encode(), expected.encode()):
            abort(400, "Your form expired or is invalid. Please go back, refresh and try again.")


def load_user():
    g.user = None
    uid = session.get("uid")
    if uid is None:
        return
    row = q_one(
        "SELECT u.user_id, u.full_name, u.email, r.name AS role FROM users u "
        "JOIN roles r ON r.role_id = u.role_id WHERE u.user_id = %s AND u.is_active = 1",
        (uid,),
    )
    if row is None:
        session.clear()
    else:
        g.user = row


def safe_next(target, default):
    """Only allow same-site relative paths (blocks open redirects like //evil.com or https://evil.com)."""
    if not target or not isinstance(target, str) or len(target) > 300:
        return default
    if not target.startswith("/") or target.startswith("//") or "\\" in target:
        return default
    if any(ord(c) < 32 for c in target):
        return default
    p = urlparse(target)
    if p.scheme or p.netloc:
        return default
    return target


def role_required(role):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            if g.user is None:
                login_ep = "director.login" if role == "director" else "auth.login"
                nxt = request.full_path.rstrip("?") if request.method == "GET" else None
                return redirect(url_for(login_ep, next=nxt) if nxt else url_for(login_ep))
            if g.user["role"] != role:
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco


CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; media-src 'self'; "
    "connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)


def init_security(app):
    from db import close_conn
    app.teardown_appcontext(close_conn)

    @app.before_request
    def _guard():
        if request.endpoint == "static":
            return
        _check_csrf()
        load_user()

    @app.after_request
    def _headers(resp):
        resp.headers["Content-Security-Policy"] = CSP
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        resp.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        if request.endpoint != "static":
            resp.headers["Cache-Control"] = "no-store"
        return resp

    app.jinja_env.globals["csrf_token"] = csrf_token

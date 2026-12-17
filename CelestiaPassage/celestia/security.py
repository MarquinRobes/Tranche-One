"""Sessions, CSRF protection, role guards, login throttling and security headers."""
import hmac
import secrets
import threading
import time
from collections import defaultdict, deque
from functools import wraps

from flask import abort, g, jsonify, request, session

from . import repository as repo
from .db import get_db
from .errors import AuthError, ForbiddenError, ValidationError

CSRF_HEADER = "X-CSRF-Token"
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


# ------------------------------------------------------------------ login throttling
class RateLimiter:
    """Small in-memory sliding-window limiter (per process)."""

    def __init__(self, limit, window_seconds):
        self.limit = limit
        self.window = window_seconds
        self._events = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key, now):
        events = self._events[key]
        while events and now - events[0] > self.window:
            events.popleft()
        return events

    def is_blocked(self, key):
        with self._lock:
            return len(self._prune(key, time.monotonic())) >= self.limit

    def record(self, key):
        with self._lock:
            now = time.monotonic()
            self._prune(key, now).append(now)

    def reset(self, key=None):
        with self._lock:
            if key is None:
                self._events.clear()
            else:
                self._events.pop(key, None)


# ------------------------------------------------------------------------ CSRF token
def csrf_token():
    token = session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf"] = token
    return token


def _check_csrf():
    sent = request.headers.get(CSRF_HEADER, "")
    expected = session.get("csrf", "")
    if not expected or not hmac.compare_digest(sent.encode(), expected.encode()):
        raise ForbiddenError("Your session expired. Refresh the page and try again.")


# ------------------------------------------------------------------- current identity
def current_user():
    if "current_user" not in g:
        user_id = session.get("uid")
        g.current_user = repo.get_user(get_db(), user_id) if user_id else None
        if user_id and g.current_user is None:
            session.clear()
    return g.current_user


def login_user(user):
    """Rotate the session on login (prevents session fixation)."""
    session.clear()
    session.permanent = True
    session["uid"] = user["id"]
    session["csrf"] = secrets.token_urlsafe(32)
    g.current_user = user


def logout_user():
    session.clear()
    g.current_user = None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            raise AuthError("Please log in to continue.")
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user is None:
                raise AuthError("Please log in to continue.")
            if user["role"] != role:
                raise ForbiddenError("You do not have permission to do that.")
            return view(*args, **kwargs)
        return wrapped
    return decorator


director_required = role_required("director")
customer_required = role_required("customer")


# -------------------------------------------------------------------------- headers
CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' https://fonts.gstatic.com",
    "img-src 'self' data:",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


def init_security(app):
    app.extensions["login_limiter"] = RateLimiter(
        app.config["LOGIN_MAX_FAILURES"], app.config["LOGIN_WINDOW_SECONDS"])
    app.extensions["signup_limiter"] = RateLimiter(10, 3600)

    @app.before_request
    def enforce_csrf():
        if request.method in UNSAFE_METHODS and request.path.startswith("/api/"):
            _check_csrf()

    @app.after_request
    def set_headers(response):
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if app.config.get("SESSION_COOKIE_SECURE"):
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

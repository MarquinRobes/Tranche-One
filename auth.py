"""Customer registration/login and shared session logic."""
from datetime import timedelta

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, session, url_for
from mysql.connector import errors as dberr
from werkzeug.security import check_password_hash, generate_password_hash

import validators as v
from db import execute, now, q_one
from security import safe_next

bp = Blueprint("auth", __name__)

GENERIC = "Invalid email or password."
_DUMMY_HASH = generate_password_hash("dummy-password-1234")  # equalises timing for unknown emails


def attempt_login(email_raw, password_raw, role):
    """Returns (user_id, error). Generic errors, lockout after N failures."""
    password_raw = password_raw if isinstance(password_raw, str) else ""
    try:
        email = v.email(email_raw)
    except v.ValidationError:
        check_password_hash(_DUMMY_HASH, password_raw)
        return None, GENERIC
    u = q_one(
        "SELECT u.user_id, u.password_hash, u.failed_logins, u.locked_until, u.is_active, r.name AS role "
        "FROM users u JOIN roles r ON r.role_id = u.role_id WHERE u.email = %s", (email,))
    if u is None or u["role"] != role:
        check_password_hash(_DUMMY_HASH, password_raw)
        return None, GENERIC
    t = now()
    if u["locked_until"] and u["locked_until"] > t:
        mins = int((u["locked_until"] - t).total_seconds() // 60) + 1
        return None, f"Too many failed attempts. Try again in about {mins} minute(s)."
    if not u["is_active"] or not check_password_hash(u["password_hash"], password_raw):
        n = u["failed_logins"] + 1
        if n >= current_app.config["MAX_FAILED_LOGINS"]:
            execute("UPDATE users SET failed_logins = 0, locked_until = %s WHERE user_id = %s",
                    (t + timedelta(minutes=current_app.config["LOCK_MINUTES"]), u["user_id"]))
        else:
            execute("UPDATE users SET failed_logins = %s WHERE user_id = %s", (n, u["user_id"]))
        return None, GENERIC
    execute("UPDATE users SET failed_logins = 0, locked_until = NULL, last_login_at = %s WHERE user_id = %s",
            (t, u["user_id"]))
    return u["user_id"], None


def start_session(user_id):
    session.clear()            # prevents session fixation
    session["uid"] = user_id
    session.permanent = True


@bp.route("/login", methods=["GET", "POST"])
def login():
    nxt = safe_next(request.values.get("next"), "")
    if g.user is not None and g.user["role"] == "customer":
        return redirect(safe_next(nxt, url_for("customer.my_bookings")))
    error, email = None, ""
    if request.method == "POST":
        email = (request.form.get("email") or "")[:150]
        uid, error = attempt_login(email, request.form.get("password"), "customer")
        if uid:
            start_session(uid)
            flash("Welcome back!", "success")
            return redirect(safe_next(nxt, url_for("customer.my_bookings")))
    return render_template("auth/login.html", error=error, email=email, next=nxt, director=False), (401 if error else 200)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user is not None:
        return redirect(url_for("main.home"))
    errors, form = {}, {}
    if request.method == "POST":
        f = request.form
        form = {k: (f.get(k) or "")[:150] for k in ("full_name", "email", "phone")}
        out = {}
        for key, fn in (("full_name", lambda: v.person_name(f.get("full_name"))),
                        ("email", lambda: v.email(f.get("email"))),
                        ("phone", lambda: v.phone(f.get("phone"))),
                        ("password", lambda: v.password(f.get("password")))):
            try:
                out[key] = fn()
            except v.ValidationError as e:
                errors[key] = str(e)
        if "password" not in errors and f.get("password") != f.get("confirm"):
            errors["confirm"] = "Passwords do not match."
        if not errors:
            try:
                _, uid = execute(
                    "INSERT INTO users (role_id, full_name, email, phone, password_hash, created_at) "
                    "VALUES ((SELECT role_id FROM roles WHERE name = 'customer'), %s, %s, %s, %s, %s)",
                    (out["full_name"], out["email"], out["phone"], generate_password_hash(out["password"]), now()))
            except dberr.IntegrityError:
                errors["email"] = "An account with this email already exists."
            else:
                start_session(uid)
                flash("Account created. Welcome to Celestia Passage!", "success")
                return redirect(url_for("customer.catalog"))
    return render_template("auth/register.html", errors=errors, form=form), (400 if errors else 200)


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))

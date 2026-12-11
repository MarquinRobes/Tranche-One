"""Public contact modal: General inquiry + Other travel services (saved for the Director to answer)."""
from datetime import timedelta

from flask import Blueprint, jsonify, request

import validators as v
from db import execute, now, q_one

bp = Blueprint("inquiry", __name__)

SERVICE_OPTIONS = {
    "passport": {"label": "Passport application type", "name": "Passport Assistance", "choices": [
        "New Passport Application", "Passport Renewal",
        "Damaged or Lost Passport Replacement", "Expedited / Rush Processing"]},
    "documents": {"label": "Document or permit needed", "name": "Travel Documents & Permits", "choices": [
        "Cross-Border Visa & Entry Clearance", "Travel Insurance & Medical Coverage",
        "Special Excursion & Heritage Permits", "Document Authentication & Notarization"]},
    "lodging": {"label": "Accommodation upgrade preference", "name": "Bespoke Villa & Lodging Upgrades", "choices": [
        "Private Cliffside or Lakeside Villa", "Heritage Suite & Penthouse Upgrade",
        "Private Butler & In-Villa Dining", "Extended Stay / Extra Nights"]},
}
MAX_PER_WINDOW = 5      # per email, per 10 minutes (basic flood guard)


def _validate(form):
    errors, d = {}, {}

    def run(key, fn):
        try:
            d[key] = fn()
        except v.ValidationError as e:
            errors[key] = str(e)

    kind = form.get("type")
    if kind not in ("general", "service"):
        return {"type": "Choose what you need help with."}, None
    d["type"] = kind
    run("name", lambda: v.person_name(form.get("name")))
    run("phone", lambda: v.phone(form.get("phone"), required=True))
    run("email", lambda: v.email(form.get("email")))
    d["service"] = d["detail"] = None
    if kind == "general":
        run("questions", lambda: v.text(form.get("questions"), "Your questions", 10, 1000, multiline=True))
        d["message"] = d.pop("questions", None)
    else:
        cat = (form.get("service") or "").strip()
        if cat not in SERVICE_OPTIONS:
            errors["service"] = "Choose a service."
        else:
            d["service"] = cat
            det = (form.get("serviceDetail") or "").strip()
            if det not in SERVICE_OPTIONS[cat]["choices"]:
                errors["serviceDetail"] = "Choose one of the listed options."
            else:
                d["detail"] = det
        run("message", lambda: v.text(form.get("notes"), "Additional details", 0, 1000, multiline=True, required=False))
    return errors, d


@bp.route("/inquiries", methods=["POST"])
def submit():
    errors, d = _validate(request.form)
    if errors:
        return jsonify(ok=False, errors=errors), 400
    t = now()
    recent = q_one("SELECT COUNT(*) AS c FROM inquiries WHERE email = %s AND created_at > %s",
                   (d["email"], t - timedelta(minutes=10)))["c"]
    if recent >= MAX_PER_WINDOW:
        return jsonify(ok=False, errors={"email": "Too many requests from this email. Please try again later."}), 429
    execute("INSERT INTO inquiries (inquiry_type, service_category, service_detail, full_name, phone, email, "
            "message, status, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, 'new', %s)",
            (d["type"], d["service"], d["detail"], d["name"], d["phone"], d["email"], d.get("message"), t))
    label = "general inquiry" if d["type"] == "general" else "travel service request"
    if d["detail"]:
        label += " (%s)" % d["detail"]
    return jsonify(ok=True, message="Thank you for choosing Celestia Passage, %s. We’ve received your %s and will reach out to %s within one business day." % (d["name"], label, d["email"]))

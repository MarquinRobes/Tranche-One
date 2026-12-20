"""Server-side input validation. Nothing from the browser is trusted."""
import re
import unicodedata
from datetime import date, timedelta

from .errors import ValidationError

EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PASSPORT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 /\-]{2,29}$")
PHONE_RE = re.compile(r"^[0-9+()\-. ]{7,20}$")
PACKAGE_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
NAME_PUNCTUATION = set(" .,'’-")

BOOKING_STATUSES = ("Pending", "Confirmed", "Cancelled")
TICKET_STATUSES = ("Open", "In Progress", "Resolved")
TICKET_KINDS = {"inquiry": "General Inquiry", "services": "Travel Service"}
MAX_TRAVELERS = 10
MAX_BOOKING_DAYS_AHEAD = 730


def _fail(message, field=None):
    raise ValidationError(message, field)


def _has_control_chars(value, allow_newlines=False):
    for ch in value:
        if unicodedata.category(ch) == "Cc":
            if allow_newlines and ch in "\n\r\t":
                continue
            return True
    return False


def clean_text(value, label, *, field=None, min_len=1, max_len=200, required=True,
               multiline=False, forbid_markup=True, default=""):
    """Strip, normalise and bound a text value. Rejects control characters and,
    for short identity-style fields, angle brackets (output is escaped as well)."""
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            _fail(f"{label} is required.", field)
        return default
    if not isinstance(value, str):
        _fail(f"{label} must be text.", field)
    value = unicodedata.normalize("NFC", value).strip()
    if _has_control_chars(value, allow_newlines=multiline):
        _fail(f"{label} contains invalid characters.", field)
    if forbid_markup and ("<" in value or ">" in value):
        _fail(f"{label} cannot contain < or > characters.", field)
    if len(value) < min_len:
        _fail(f"{label} must be at least {min_len} characters.", field)
    if len(value) > max_len:
        _fail(f"{label} must be at most {max_len} characters.", field)
    return value


def clean_email(value, label="Email", field="email"):
    value = clean_text(value, label, field=field, max_len=254).lower()
    if not EMAIL_RE.match(value):
        _fail(f"Enter a valid {label.lower()} address.", field)
    return value


def clean_int(value, label, *, field=None, minimum=None, maximum=None):
    if isinstance(value, bool):
        _fail(f"{label} must be a whole number.", field)
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, str) and re.fullmatch(r"-?\d{1,12}", value.strip()):
        value = int(value.strip())
    if not isinstance(value, int):
        _fail(f"{label} must be a whole number.", field)
    if minimum is not None and value < minimum:
        _fail(f"{label} must be at least {minimum}.", field)
    if maximum is not None and value > maximum:
        _fail(f"{label} must be at most {maximum}.", field)
    return value


def clean_choice(value, label, choices, *, field=None):
    if not isinstance(value, str) or value not in choices:
        _fail(f"{label} must be one of: {', '.join(choices)}.", field)
    return value


def clean_travel_date(value, today=None):
    today = today or date.today()
    if not isinstance(value, str) or not DATE_RE.match(value):
        _fail("Choose a valid departure date.", "date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        _fail("Choose a valid departure date.", "date")
    if parsed < today + timedelta(days=1):
        _fail("Departure date must be tomorrow or later.", "date")
    if parsed > today + timedelta(days=MAX_BOOKING_DAYS_AHEAD):
        _fail("Departure date is too far in the future.", "date")
    return parsed.isoformat()


def clean_person_name(value, label="Full name", field="fullName"):
    value = clean_text(value, label, field=field, min_len=2, max_len=100)
    for ch in value:
        if ch in NAME_PUNCTUATION:
            continue
        if unicodedata.category(ch)[0] not in ("L", "M"):
            _fail(f"{label} may only contain letters, spaces, and . ' - characters.", field)
    return value


def clean_passenger(raw, *, require_id=False):
    if not isinstance(raw, dict):
        _fail("Each passenger must be an object.", "passengers")
    passport = clean_text(raw.get("passportNo"), "Passport / ID number", field="passportNo",
                          min_len=3, max_len=30)
    if not PASSPORT_RE.match(passport):
        _fail("Passport / ID number may only contain letters, numbers, spaces, / and -.", "passportNo")
    dietary = clean_text(raw.get("dietary"), "Dietary notes", field="dietary", max_len=150,
                         required=False, forbid_markup=False, default="None")
    passenger = {
        "fullName": clean_person_name(raw.get("fullName")),
        "age": clean_int(raw.get("age"), "Age", field="age", minimum=1, maximum=120),
        "passportNo": passport,
        "dietary": dietary or "None",
    }
    if require_id:
        passenger["id"] = clean_text(raw.get("id"), "Passenger id", field="id", max_len=60)
    return passenger


def clean_booking_payload(data, today=None):
    if not isinstance(data, dict):
        _fail("Invalid request.")
    package_key = clean_text(data.get("package"), "Package", field="package", max_len=40)
    if not PACKAGE_KEY_RE.match(package_key):
        _fail("Choose a valid journey.", "package")
    count = clean_int(data.get("travelers"), "Travelers", field="travelers",
                      minimum=1, maximum=MAX_TRAVELERS)
    passengers_raw = data.get("passengers")
    if not isinstance(passengers_raw, list) or len(passengers_raw) != count:
        _fail("Provide one passenger record for every traveler.", "passengers")
    return {
        "package_key": package_key,
        "travel_date": clean_travel_date(data.get("date"), today),
        "travelers": count,
        "name": clean_person_name(data.get("name"), "Account holder", "name"),
        "email": clean_email(data.get("email"), "Account email"),
        "passengers": [clean_passenger(p) for p in passengers_raw],
    }


def clean_passenger_updates(data):
    raw = data.get("passengers") if isinstance(data, dict) else None
    if not isinstance(raw, list) or not raw or len(raw) > MAX_TRAVELERS:
        _fail("Provide the passenger records to update.", "passengers")
    updates = [clean_passenger(p, require_id=True) for p in raw]
    if len({p["id"] for p in updates}) != len(updates):
        _fail("Duplicate passenger records were submitted.", "passengers")
    return updates


def clean_package_payload(data):
    if not isinstance(data, dict):
        _fail("Invalid request.")
    active = data.get("active")
    if not isinstance(active, bool):
        _fail("Visibility must be Active or Archived.", "active")
    return {
        "nation": clean_text(data.get("nation"), "Nation name", field="nation", max_len=60),
        "eyebrow": clean_text(data.get("eyebrow"), "Eyebrow subtitle", field="eyebrow", max_len=80),
        "title": clean_text(data.get("title"), "Package title", field="title", max_len=120),
        "price": clean_int(data.get("price"), "Rate per traveler", field="price",
                           minimum=1000, maximum=10_000_000),
        "slots": clean_int(data.get("slots"), "Available slots", field="slots",
                           minimum=0, maximum=100),
        "duration": clean_text(data.get("duration"), "Duration", field="duration", max_len=40),
        "active": active,
        "description": clean_text(data.get("description"), "Description", field="description",
                                  max_len=600, multiline=True, forbid_markup=False),
    }


def clean_ticket_payload(data):
    if not isinstance(data, dict):
        _fail("Invalid request.")
    kind = clean_choice(data.get("kind"), "Request type", tuple(TICKET_KINDS), field="kind")
    phone = clean_text(data.get("phone"), "Phone number", field="phone", max_len=20,
                       required=(kind == "inquiry"))
    if phone and (not PHONE_RE.match(phone) or sum(c.isdigit() for c in phone) < 7):
        _fail("Enter a valid phone number.", "phone")
    return {
        "kind": kind,
        "type_label": TICKET_KINDS[kind],
        "name": clean_person_name(data.get("name"), "Full name", "name"),
        "email": clean_email(data.get("email")),
        "phone": phone,
        "topic": clean_text(data.get("topic"), "Topic", field="topic", max_len=150),
        "message": clean_text(data.get("message"), "Message", field="message", max_len=2000,
                              multiline=True, forbid_markup=False),
    }


def clean_ticket_update(data):
    if not isinstance(data, dict):
        _fail("Invalid request.")
    return {
        "status": clean_choice(data.get("status"), "Status", TICKET_STATUSES, field="status"),
        "director_reply": clean_text(data.get("directorReply"), "Reply", field="directorReply",
                                     max_len=2000, required=False, multiline=True,
                                     forbid_markup=False),
    }


def clean_signup(data):
    if not isinstance(data, dict):
        _fail("Invalid request.")
    password = data.get("password")
    if not isinstance(password, str) or not (6 <= len(password) <= 128):
        _fail("Password must be between 6 and 128 characters.", "password")
    return {
        "name": clean_person_name(data.get("name"), "Full name", "name"),
        "email": clean_email(data.get("email")),
        "password": password,
    }


def clean_search(value, max_len=80):
    """Optional search box text. Returns '' when empty/invalid so filters just don't apply."""
    if not isinstance(value, str):
        return ""
    value = value.strip()[:max_len]
    return "" if _has_control_chars(value) else value


def like_pattern(term):
    """Escape LIKE wildcards so user text is matched literally (used with ESCAPE '\\')."""
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"

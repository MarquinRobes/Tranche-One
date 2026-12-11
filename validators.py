"""Server-side input validation. Every user-supplied value passes through here
before it reaches the database (the DB layer is separately protected by prepared statements)."""
import re
import unicodedata
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation


class ValidationError(ValueError):
    pass


_CTRL_SINGLE = re.compile(r"[\x00-\x1f\x7f]")
_CTRL_MULTI = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_NAME = re.compile(r"[^\W\d_]+(?:[ .'’\-][^\W\d_]+)*\.?")
_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
_PHONE = re.compile(r"\+?[0-9][0-9 \-()]{6,19}")
_PASSPORT = re.compile(r"[A-Z0-9]{6,12}")
_FILE = re.compile(r"[A-Za-z0-9_\-]{1,80}\.(?:webp|png|jpe?g|avif|gif)")
_REF = re.compile(r"[A-Za-z0-9\-]{1,20}")


def text(value, label, min_len=1, max_len=255, multiline=False, required=True):
    s = unicodedata.normalize("NFC", value if isinstance(value, str) else "").strip()
    if not multiline:
        s = " ".join(s.split())
    if not s:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    if (_CTRL_MULTI if multiline else _CTRL_SINGLE).search(s):
        raise ValidationError(f"{label} contains invalid characters.")
    if len(s) < min_len or len(s) > max_len:
        raise ValidationError(f"{label} must be {min_len}-{max_len} characters.")
    return s


def person_name(value, label="Full name", required=True):
    s = text(value, label, 2, 120, required=required)
    if s is not None and not _NAME.fullmatch(s):
        raise ValidationError(f"{label} may contain letters, spaces, apostrophes, hyphens and periods only.")
    return s


def email(value, label="Email"):
    s = text(value, label, 5, 150).lower()
    if not _EMAIL.fullmatch(s):
        raise ValidationError("Enter a valid email address.")
    return s


def phone(value, label="Phone", required=False):
    s = text(value, label, required=required)
    if s is not None and not _PHONE.fullmatch(s):
        raise ValidationError("Enter a valid phone number (digits, +, spaces, dashes, brackets).")
    return s


def password(value, label="Password"):
    s = value if isinstance(value, str) else ""
    if len(s) < 10 or len(s) > 128:
        raise ValidationError("Password must be 10-128 characters.")
    if not re.search(r"[A-Za-z]", s) or not re.search(r"\d", s):
        raise ValidationError("Password must contain at least one letter and one number.")
    return s


def integer(value, label, lo, hi):
    s = (value if isinstance(value, str) else "").strip()
    if not re.fullmatch(r"[0-9]{1,9}", s):
        raise ValidationError(f"{label} must be a whole number.")
    n = int(s)
    if n < lo or n > hi:
        raise ValidationError(f"{label} must be between {lo} and {hi}.")
    return n


def money(value, label, lo=Decimal("0"), hi=Decimal("1000000")):
    s = (value if isinstance(value, str) else "").strip().replace(",", "")
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,2})?", s):
        raise ValidationError(f"{label} must be a valid amount (up to 2 decimals).")
    try:
        d = Decimal(s)
    except InvalidOperation:
        raise ValidationError(f"{label} must be a valid amount.")
    if d < lo or d > hi:
        raise ValidationError(f"{label} must be between {lo} and {hi}.")
    return d.quantize(Decimal("0.01"))


def iso_date(value, label):
    s = (value if isinstance(value, str) else "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValidationError(f"{label} must be a valid date.")
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{label} must be a valid date.")


def birth_date(value, today, label="Birth date"):
    d = iso_date(value, label)
    if d > today:
        raise ValidationError(f"{label} cannot be in the future.")
    if d < date(1900, 1, 1):
        raise ValidationError(f"{label} is not valid.")
    return d


def future_date(value, today, label="Date", min_days_ahead=1):
    d = iso_date(value, label)
    if d < today + timedelta(days=min_days_ahead):
        raise ValidationError(f"{label} must be at least {min_days_ahead} day(s) from today.")
    if d > today + timedelta(days=1095):
        raise ValidationError(f"{label} is too far in the future.")
    return d


def nationality(value, label="Nationality"):
    s = text(value, label, 2, 60)
    if not re.fullmatch(r"[^\W\d_]+(?:[ \-][^\W\d_]+)*", s):
        raise ValidationError(f"{label} must contain letters only.")
    return s


def passport(value, label="Passport no."):
    s = text(value, label, required=False)
    if s is None:
        return None
    s = s.upper().replace(" ", "")
    if not _PASSPORT.fullmatch(s):
        raise ValidationError(f"{label} must be 6-12 letters/digits.")
    return s


def image_file(value, label="Image file"):
    s = text(value, label, 5, 120)
    if not _FILE.fullmatch(s):
        raise ValidationError(f"{label} must be a plain file name like 'liyue.webp' (png, jpg, webp, avif, gif).")
    return s


def choice(value, allowed, label, required=False):
    s = (value if isinstance(value, str) else "").strip()
    if not s:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    if s not in allowed:
        raise ValidationError(f"{label} is not a valid choice.")
    return s


def search_term(value, max_len=60):
    s = " ".join((value if isinstance(value, str) else "").split())
    s = _CTRL_SINGLE.sub("", s)[:max_len]
    return s or None


def like_pattern(term):
    """Escape LIKE wildcards in user input and wrap for a contains-search (still bound as a parameter)."""
    if term is None:
        return None
    esc = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return "%" + esc + "%"


def reference(value):
    s = (value if isinstance(value, str) else "").strip()
    return s if _REF.fullmatch(s) else None


def filter_choice(value, allowed):
    """For GET filters: an unknown value is ignored (None) instead of raising."""
    s = (value if isinstance(value, str) else "").strip()
    return s if s in allowed else None

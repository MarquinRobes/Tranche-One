"""Serves the HTML shells. The templates are static files and are returned exactly as written;
all rendering happens in static/js/script.js."""
import re

from flask import Blueprint, abort, redirect, render_template, url_for

from . import repository as repo
from .db import get_db
from .security import current_user
from .validators import PACKAGE_KEY_RE

bp = Blueprint("pages", __name__)

# Shells that ship with the project (everything except index/director is a nation page).
NATION_TEMPLATES = {"mondstadt", "liyue", "inazuma", "sumeru", "fontaine", "natlan", "snezhnaya"}
_NATION_ATTR = re.compile(r'data-nation="[a-z0-9_]*"')


@bp.get("/")
@bp.get("/index.html")
def index():
    return render_template("index.html")


@bp.get("/director.html")
def director():
    user = current_user()
    if not user or user["role"] != "director":
        return redirect(url_for("pages.index"))
    return render_template("director.html")


@bp.get("/<key>.html")
def nation(key):
    if not PACKAGE_KEY_RE.match(key):
        abort(404)
    if key in NATION_TEMPLATES:
        return render_template(f"{key}.html")
    # Packages the director creates later reuse a nation shell; the page script reads
    # data-nation to decide what to draw. The key is regex-validated above.
    package = repo.get_package(get_db(), key)
    if not package or not package["active"]:
        abort(404)
    shell = render_template("mondstadt.html")
    return _NATION_ATTR.sub(f'data-nation="{key}"', shell, count=1)

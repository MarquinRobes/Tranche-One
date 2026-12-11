import ast, re
from pathlib import Path
from conftest import post, login, sql, slot_of

ROOT = Path(__file__).resolve().parent.parent
SQL_WORDS = re.compile(r"^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE|DROP|ALTER)\b", re.I)
APP_FILES = ["app.py", "inquiries.py", "auth.py", "customer.py", "director.py", "services.py", "security.py", "db.py"]
SQLI = ["' OR '1'='1", "'; DROP TABLE users; --", "\" OR 1=1 --", "1; DELETE FROM bookings", "admin'--", "%' OR 1=1 --", "\\"]
XSS = '<script>alert(1)</script>'

def _is_sql(node):
    return isinstance(node, ast.Constant) and isinstance(node.value, str) and SQL_WORDS.match(node.value)

def test_every_sql_statement_is_a_literal_with_placeholders():
    """AST scan: no f-strings, +, %-formatting or .format() may build SQL; db helpers take literals only."""
    problems = []
    for name in APP_FILES:
        tree = ast.parse((ROOT / name).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                txt = "".join(p.value for p in node.values if isinstance(p, ast.Constant))
                if SQL_WORDS.match(txt):
                    problems.append((name, node.lineno, "f-string SQL"))
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
                for side in (node.left, node.right):
                    if _is_sql(side):
                        problems.append((name, node.lineno, "SQL built with +/%"))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format" and _is_sql(node.func.value):
                problems.append((name, node.lineno, ".format SQL"))
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") in ("q_all", "q_one", "execute"):
                first = node.args[0] if node.args else None
                if first is not None and not (isinstance(first, ast.Constant) or isinstance(first, ast.Name) and first.id == "sql"):
                    problems.append((name, node.lineno, "db helper called with non-literal SQL"))
    assert not problems, problems

def test_db_layer_uses_prepared_cursor():
    src = (ROOT / "db.py").read_text()
    assert "prepared=True" in src and src.count(".cursor(") == 1

def test_templates_have_no_unsafe_output_or_inline_code():
    for f in (ROOT / "templates").rglob("*.html"):
        t = f.read_text()
        assert "|safe" not in t and "Markup" not in t and "autoescape false" not in t, f
        assert not re.search(r"<script\b(?![^>]*\bsrc=)", t), f"inline script in {f}"
        assert not re.search(r"\son[a-z]+\s*=", t), f"inline event handler in {f}"
        assert 'style="' not in t, f"inline style in {f}"
    for f in ROOT.glob("*.py"):
        assert "render_template_string" not in f.read_text() and "Markup(" not in f.read_text(), f

def test_security_headers(client):
    r = client.get("/")
    h = r.headers
    assert "script-src 'self'" in h["Content-Security-Policy"] and "unsafe-inline" not in h["Content-Security-Policy"]
    assert h["X-Frame-Options"] == "DENY" and h["X-Content-Type-Options"] == "nosniff" and "Referrer-Policy" in h
    assert "no-store" in h["Cache-Control"]

def test_sqli_in_every_text_input_is_harmless(app, client):
    before = {t: sql(app, f"SELECT COUNT(*) FROM {t}")[0][0] for t in ("users", "bookings", "packages", "passengers")}
    for p in SQLI:
        client.get("/packages", query_string={"q": p, "nation": p, "max_price": p, "sort": p})
        assert login(client, p, p).status_code == 401
        assert post(client, "/register", {"full_name": p, "email": p + "@x.com", "password": p, "confirm": p}, page="/register").status_code == 400
    login(client)
    for p in SQLI:
        assert client.get("/bookings", query_string={"status": p}).status_code == 200
        post(client, "/bookings/1/passengers", {"full_name": p, "birth_date": p, "nationality": p, "passport_no": p, "dietary_notes": p}, page="/bookings")
    d = app.test_client(); login(d, "director@celestiapassage.test", "Director123", director=True)
    for p in SQLI:
        for u in ("/director/", "/director/passengers", "/director/packages"):
            assert d.get(u, query_string={"q": p, "status": p, "package": p, "booking": p, "date_from": p, "page": p}).status_code == 200
    after = {t: sql(app, f"SELECT COUNT(*) FROM {t}")[0][0] for t in before}
    assert after == before                                                    # nothing dropped/deleted/inserted
    # quote characters are stored literally and safely when a field allows them
    post(client, "/bookings/1/passengers", {"full_name": "Conan O'Neil", "birth_date": "1990-01-01", "nationality": "Irish", "dietary_notes": "'; DROP TABLE users; --"}, page="/bookings")
    assert sql(app, "SELECT dietary_notes FROM passengers WHERE full_name=%s", ("Conan O'Neil",))[0][0] == "'; DROP TABLE users; --"

def test_sqli_login_bypass_fails(client):
    assert login(client, "lumine@example.com' --", "x").status_code == 401
    assert login(client, "' OR 1=1 --", "' OR 1=1 --").status_code == 401

def test_xss_is_escaped_everywhere(app, client):
    login(client)
    bid = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]
    # dietary notes allow '<' (free text) -> must be escaped on output in customer AND director views
    post(client, f"/bookings/{bid}/passengers", {"full_name": "Xss Tester", "birth_date": "1990-01-01", "nationality": "Filipino", "dietary_notes": XSS}, page=f"/bookings/{bid}")
    html = client.get(f"/bookings/{bid}").get_data(as_text=True)
    assert XSS not in html and "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    d = app.test_client(); login(d, "director@celestiapassage.test", "Director123", director=True)
    for u in ("/director/passengers", f"/director/bookings/{bid}"):
        h = d.get(u).get_data(as_text=True)
        assert XSS not in h and "&lt;script&gt;" in h
    # director-authored package content is escaped for customers
    page = "/director/packages/new"
    post(d, page, {"nation_id": "1", "title": "<img src=x onerror=alert(1)>", "description": XSS + " long enough text", "price_per_person": "100",
                   "days": "2", "nights": "1", "image_file": "x.webp", "is_active": "1", "stops": XSS}, page=page)
    pid = sql(app, "SELECT MAX(package_id) FROM packages")[0][0]
    for u in ("/packages", f"/packages/{pid}", "/"):
        h = client.get(u).get_data(as_text=True)
        assert "<img src=x" not in h and XSS not in h
    assert "&lt;img src=x" in client.get(f"/packages/{pid}").get_data(as_text=True)
    # reflected input in search box / error messages
    h = client.get("/packages", query_string={"q": XSS}).get_data(as_text=True)
    assert XSS not in h and "&lt;script&gt;" in h
    anon = app.test_client()
    h = login(anon, XSS + "@x.com", "x").get_data(as_text=True)
    assert XSS not in h
    r = post(anon, "/register", {"full_name": XSS, "email": "a@b.co", "password": "x", "confirm": "y"}, page="/register")
    assert XSS not in r.get_data(as_text=True)

def test_register_name_rejects_markup(client):
    r = post(client, "/register", {"full_name": "<b>x</b>", "email": "n@x.com", "password": "Geo12345678", "confirm": "Geo12345678"}, page="/register")
    assert r.status_code == 400

def test_unknown_routes_and_methods_dont_leak(client):
    assert client.get("/nope").status_code == 404
    r = client.get("/static/../config.py")
    assert r.status_code == 404
    assert client.get("/static/%2e%2e/config.py").status_code == 404
    assert b"Traceback" not in client.get("/packages/99999").data
    assert client.get("/packages/abc").status_code == 404
    assert client.delete("/packages").status_code in (405, 400)

def test_large_request_rejected(client):
    r = client.post("/login", data={"x": "a" * 70000})
    assert r.status_code == 413

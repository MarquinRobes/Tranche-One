from conftest import post, login, token, sql

def test_register_and_login_flow(client, app):
    r = post(client, "/register", {"full_name": "Zhongli Rex", "email": "ZHONGLI@example.com", "phone": "+63 917 123 4567",
             "password": "Geo12345678", "confirm": "Geo12345678"}, page="/register")
    assert r.status_code == 302
    assert client.get("/bookings").status_code == 200
    pw = sql(app, "SELECT password_hash FROM users WHERE email='zhongli@example.com'")[0][0]
    assert pw.startswith(("scrypt:", "pbkdf2:")) and "Geo12345678" not in pw

def test_register_validation(client):
    bad = [{"full_name": "A", "email": "x", "password": "short", "confirm": "x"},
           {"full_name": "<script>alert(1)</script>", "email": "a@b.co", "password": "Geo12345678", "confirm": "Geo12345678"},
           {"full_name": "Ok Name", "email": "a@b.co", "password": "onlyletterspass", "confirm": "onlyletterspass"},
           {"full_name": "Ok Name", "email": "a@b.co", "password": "Geo12345678", "confirm": "Different12345"},
           {"full_name": "Ok Name", "email": "lumine@example.com", "password": "Geo12345678", "confirm": "Geo12345678"}]
    for b in bad:
        r = post(client, "/register", b, page="/register")
        assert r.status_code == 400, b

def test_login_generic_error_and_lockout(client, app):
    r = login(client, "lumine@example.com", "wrong")
    r2 = login(client, "nobody@example.com", "wrong")
    assert r.status_code == r2.status_code == 401
    assert "Invalid email or password." in r.get_data(as_text=True) and "Invalid email or password." in r2.get_data(as_text=True)
    for _ in range(4):
        login(client, "lumine@example.com", "wrong")
    r = login(client, "lumine@example.com", "Customer123")       # correct pw but now locked
    assert r.status_code == 401 and "Too many failed attempts" in r.get_data(as_text=True)
    assert client.get("/bookings").status_code == 302

def test_roles_are_separated(client, app):
    # customer credentials do not work on the director form and vice-versa
    assert login(client, "lumine@example.com", "Customer123", director=True).status_code == 401
    assert login(client, "director@celestiapassage.test", "Director123").status_code == 401
    login(client)                                    # customer session
    assert client.get("/director/").status_code == 403
    assert client.get("/director/packages").status_code == 403
    c2 = app.test_client()
    login(c2, "director@celestiapassage.test", "Director123", director=True)
    assert c2.get("/director/").status_code == 200
    assert c2.get("/bookings").status_code == 403

def test_logout_and_protected(cust):
    assert cust.get("/bookings").status_code == 200
    r = post(cust, "/logout", page="/bookings")
    assert r.status_code == 302
    assert cust.get("/bookings").status_code == 302
    assert cust.post("/logout").status_code == 400      # no CSRF token

def test_open_redirect_blocked(client):
    for nxt in ["https://evil.com", "//evil.com", "/\\evil.com", "javascript:alert(1)"]:
        r = post(client, "/login", {"email": "lumine@example.com", "password": "Customer123", "next": nxt})
        assert r.status_code == 302 and "evil" not in r.headers["Location"] and "javascript" not in r.headers["Location"]
        post(client, "/logout", page="/bookings")
    r = post(client, "/login", {"email": "lumine@example.com", "password": "Customer123", "next": "/packages"})
    assert r.headers["Location"] == "/packages"

def test_csrf_required_everywhere(client, cust):
    for url in ["/bookings/1/cancel", "/bookings/1/passengers"]:
        assert cust.post(url, data={}).status_code == 400
    assert cust.post("/login", data={"email": "a", "password": "b"}).status_code == 400
    assert cust.post("/login", data={"csrf_token": "forged"}).status_code == 400

def test_session_cookie_flags(client):
    r = login(client)
    c = r.headers.get("Set-Cookie", "")
    assert "HttpOnly" in c and "SameSite=Lax" in c

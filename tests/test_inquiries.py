import re
from conftest import post, token, sql, login

GEN = {"type": "general", "name": "Amber Baron", "phone": "+63 912 345 6789", "email": "amber@example.com",
       "questions": "Do you arrange group trips for 12 people to Liyue?"}
SRV = {"type": "service", "name": "Amber Baron", "phone": "09123456789", "email": "amber@example.com",
       "service": "passport", "serviceDetail": "Passport Renewal", "notes": ""}


def send(client, data):
    return client.post("/inquiries", data={**data, "csrf_token": token(client, "/")})


def test_modal_present_on_pages(client):
    for url in ("/", "/journeys"):
        html = client.get(url).get_data(as_text=True)
        assert "How may we assist you?" in html and 'id="inquiry-form"' in html and 'id="services-form"' in html
        assert "Other Travel Services" in html and "General Inquiries" in html
        assert "<script>" not in html.replace('<script src', '')  # no inline script (CSP)


def test_general_inquiry_saved(client, app):
    r = send(client, GEN)
    assert r.status_code == 200 and r.get_json()["ok"]
    row = sql(app, "SELECT inquiry_type, full_name, email, message, status FROM inquiries")[0]
    assert row[0] == "general" and row[1] == "Amber Baron" and row[4] == "new"


def test_service_inquiry_saved(client, app):
    r = send(client, {**SRV, "notes": "Renew before March"})
    assert r.status_code == 200
    row = sql(app, "SELECT inquiry_type, service_category, service_detail, message FROM inquiries")[0]
    assert tuple(row) == ("service", "passport", "Passport Renewal", "Renew before March")


def test_validation_rejects_bad_input(client, app):
    bad = [
        {**GEN, "name": "<script>alert(1)</script>"}, {**GEN, "email": "nope"}, {**GEN, "phone": "abc"},
        {**GEN, "questions": "short"}, {**GEN, "questions": ""}, {**GEN, "type": "other"},
        {**SRV, "service": "hack"}, {**SRV, "serviceDetail": "Passport Renewal' OR 1=1"},
        {**SRV, "service": "lodging"},  # detail belongs to passport, not lodging
    ]
    for b in bad:
        r = send(client, b)
        assert r.status_code == 400 and not r.get_json()["ok"], b
    assert sql(app, "SELECT COUNT(*) FROM inquiries")[0][0] == 0


def test_csrf_required(client, app):
    assert client.post("/inquiries", data=GEN).status_code == 400
    assert sql(app, "SELECT COUNT(*) FROM inquiries")[0][0] == 0


def test_sql_injection_stored_as_text(client, app):
    send(client, {**GEN, "questions": "'; DROP TABLE users; -- please help me plan"})
    assert sql(app, "SELECT COUNT(*) FROM users")[0][0] >= 3
    assert "DROP TABLE" in sql(app, "SELECT message FROM inquiries")[0][0]


def test_flood_guard(client):
    codes = [send(client, GEN).status_code for _ in range(7)]
    assert codes.count(200) == 5 and 429 in codes


def test_director_inquiries_and_xss_escaped(client, app, director):
    send(client, {**GEN, "questions": "<img src=x onerror=alert(1)> need help with a trip"})
    html = director.get("/director/inquiries").get_data(as_text=True)
    assert "Amber Baron" in html and "<img src=x" not in html and "&lt;img src=x" in html
    iid = sql(app, "SELECT inquiry_id FROM inquiries")[0][0]
    t = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    r = director.post(f"/director/inquiries/{iid}/status", data={"csrf_token": t, "status": "handled"})
    assert r.status_code == 302
    assert sql(app, "SELECT status, handled_by FROM inquiries")[0][0] == "handled"
    assert "handled" in director.get("/director/inquiries?status=handled").get_data(as_text=True).lower()
    assert "Amber Baron" not in director.get("/director/inquiries?status=new").get_data(as_text=True)
    director.post(f"/director/inquiries/{iid}/status", data={"csrf_token": t, "status": "new"})
    assert sql(app, "SELECT status FROM inquiries")[0][0] == "new"
    assert director.post(f"/director/inquiries/{iid}/status", data={"csrf_token": t, "status": "bogus"}).status_code == 400
    assert director.get("/director/inquiries?status=zzz&type=%27&page=abc&q=%25").status_code == 200


def test_inquiries_director_only(cust, client):
    assert cust.get("/director/inquiries").status_code in (401, 403, 302)
    assert client.get("/director/inquiries").status_code in (401, 403, 302)

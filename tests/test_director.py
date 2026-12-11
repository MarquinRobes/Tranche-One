import re
from datetime import date, timedelta
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
from decimal import Decimal
from conftest import post, login, sql, slot_of

def dpost(c, url, data=None, page="/director/"):
    return post(c, url, data, page=page)

def test_kpis_match_database(director, app):
    html = director.get("/director/").get_data(as_text=True)
    nums = re.findall(r'<div class="card kpi[^"]*"><small>([^<]+)</small><strong>([^<]+)</strong>', html)
    k = {a: b for a, b in nums}
    assert k["Total bookings"] == "4" and k["Pending"] == "2" and k["Confirmed"] == "1" and k["Active packages"] == "7"
    # revenue = confirmed (4*18000 + 3500) + completed (2*12500)
    assert k["Total revenue (confirmed + completed)"] == "₱%s" % f"{4*18000+3500+2*12500:,}"

def test_kpis_update_live(director, app):
    bid = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]
    assert dpost(director, f"/director/bookings/{bid}/status", {"to": "confirmed"}).status_code == 302
    html = director.get("/director/").get_data(as_text=True)
    assert re.search(r"Confirmed</small><strong>2<", html) and re.search(r"Pending</small><strong>1<", html)
    assert f"₱{4*18000+3500+2*12500+2*12500+2*1500:,}" in html

def test_queue_search_filter_sort_paging(director, app):
    g = lambda q: director.get("/director/" + q).get_data(as_text=True)
    assert "CP-D4E5F6" in g("?q=paimon") and "CP-A1B2C3" not in g("?q=paimon")
    assert "CP-A1B2C3" in g("?q=CP-A1B2")
    assert "CP-A1B2C3" in g("?q=lumine%40example")
    assert g("?status=confirmed").count("CP-") == 1 + g("?status=confirmed").count("CP-") - 1
    assert "CP-K2M3N4" in g("?status=completed") and "CP-A1B2C3" not in g("?status=completed")
    assert "CP-G7H8J9" in g("?package=5") and "CP-A1B2C3" not in g("?package=5")
    assert "0 bookings" in g("?q=zzzzzz")
    assert "0 bookings" in g("?q=%25")                          # LIKE wildcard escaped
    assert g("?status=nonsense&sort=hack&package=abc&date_from=bad&page=-5&page=zz")      # no crash
    assert director.get("/director/?sort=departure").status_code == 200
    for i in range(12):                                         # paging
        sql(app, "INSERT INTO bookings (reference,user_id,slot_id,travelers,unit_price,status_id,payment_deadline,created_at,updated_at) SELECT %s,2,1,1,1,1,NOW()+INTERVAL 1 DAY,NOW(),NOW()", ("CP-T%05d" % i,))
    assert "Page 1 of 2" in g("") and "Page 2 of 2" in g("?page=2") and "Page 2 of 2" in g("?page=99")

def test_status_workflow(director, app):
    ref = lambda r: sql(app, "SELECT booking_id FROM bookings WHERE reference=%s", (r,))[0][0]
    st = lambda i: sql(app, "SELECT st.name FROM bookings b JOIN booking_statuses st USING(status_id) WHERE booking_id=%s", (i,))[0][0]
    p, c, done = ref("CP-A1B2C3"), ref("CP-D4E5F6"), ref("CP-K2M3N4")
    dpost(director, f"/director/bookings/{p}/status", {"to": "completed"})      # pending -> completed invalid
    assert st(p) == "pending"
    dpost(director, f"/director/bookings/{c}/status", {"to": "completed"})      # confirmed but departs in future
    assert st(c) == "confirmed"
    dpost(director, f"/director/bookings/{done}/status", {"to": "pending"})     # completed is final
    assert st(done) == "completed"
    assert dpost(director, f"/director/bookings/{p}/status", {"to": "bogus"}).status_code == 400
    dpost(director, f"/director/bookings/{p}/status", {"to": "confirmed"}); assert st(p) == "confirmed"
    sql(app, "UPDATE package_slots SET departure_date = CURDATE() - INTERVAL 1 DAY WHERE slot_id=(SELECT slot_id FROM bookings WHERE booking_id=%s)", (p,))
    dpost(director, f"/director/bookings/{p}/status", {"to": "completed"}); assert st(p) == "completed"
    dpost(director, f"/director/bookings/{c}/status", {"to": "cancelled"}); assert st(c) == "cancelled"
    assert sql(app, "SELECT cancel_reason FROM bookings WHERE booking_id=%s", (c,))[0][0] == "Cancelled by director"
    assert sql(app, "SELECT COUNT(*) FROM audit_log WHERE action='status_change'")[0][0] >= 3
    assert director.get(f"/director/bookings/{p}").status_code == 200
    assert director.get("/director/bookings/99999").status_code == 404

def test_status_next_redirect_safe(director, app):
    bid = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]
    r = dpost(director, f"/director/bookings/{bid}/status", {"to": "confirmed", "next": "https://evil.com"})
    assert "evil" not in r.headers["Location"]

PKG = {"nation_id": "2", "title": "Test Harbor Retreat", "description": "A relaxing test journey through the harbor.", "price_per_person": "9,999.50",
       "days": "3", "nights": "2", "image_file": "test.webp", "is_active": "1", "stops": "Stop One\nStop Two\n\n"}

def test_package_crud(director, app):
    page = "/director/packages/new"
    r = dpost(director, page, PKG, page)
    assert r.status_code == 302
    pid = sql(app, "SELECT package_id, price_per_person FROM packages WHERE title='Test Harbor Retreat'")[0]
    assert pid[1] == Decimal("9999.50")
    assert [s[0] for s in sql(app, "SELECT name FROM package_stops WHERE package_id=%s ORDER BY stop_order", (pid[0],))] == ["Stop One", "Stop Two"]
    assert "Test Harbor Retreat" in director.get("/director/packages").get_data(as_text=True)
    ep = f"/director/packages/{pid[0]}/edit"
    assert "9999.50" in director.get(ep).get_data(as_text=True)
    assert dpost(director, ep, dict(PKG, title="Renamed Retreat", price_per_person="1000", stops="Only"), ep).status_code == 302
    assert sql(app, "SELECT title, price_per_person FROM packages WHERE package_id=%s", (pid[0],))[0] == ("Renamed Retreat", Decimal("1000.00"))
    assert dpost(director, ep, dict(PKG, is_active=""), ep).status_code == 302
    assert "Renamed Retreat" not in director.get("/packages").get_data(as_text=True)          # inactive => hidden from customers
    assert dpost(director, f"/director/packages/{pid[0]}/delete").status_code == 302
    assert sql(app, "SELECT COUNT(*) FROM packages WHERE package_id=%s", (pid[0],))[0][0] == 0

def test_package_validation(director):
    page = "/director/packages/new"
    for bad in ({"title": "ab"}, {"price_per_person": "-5"}, {"price_per_person": "abc"}, {"days": "0"}, {"days": "2", "nights": "5"},
                {"image_file": "../../etc/passwd"}, {"image_file": "x.exe"}, {"nation_id": "999"}, {"description": "short"},
                {"stops": "\n".join(["s%d" % i for i in range(11)])}):
        assert dpost(director, page, dict(PKG, **bad), page).status_code == 400, bad

def test_delete_package_with_bookings_blocked(director, app):
    r = dpost(director, "/director/packages/1/delete", page="/director/packages")
    assert r.status_code == 302
    assert sql(app, "SELECT COUNT(*) FROM packages WHERE package_id=1")[0][0] == 1
    assert "cannot be deleted" in director.get("/director/packages").get_data(as_text=True)
    assert sql(app, "SELECT COUNT(*) FROM bookings")[0][0] == 4

def test_slot_crud(director, app):
    page = "/director/packages/6/slots"
    assert director.get(page).status_code == 200
    assert dpost(director, page, {"departure_date": D(400), "capacity": "7", "is_open": "1"}, page).status_code == 302
    sid = sql(app, "SELECT slot_id FROM package_slots WHERE package_id=6 AND departure_date=%s", (D(400),))[0][0]
    assert dpost(director, page, {"departure_date": D(400), "capacity": "7"}, page).status_code == 400      # duplicate date
    assert dpost(director, page, {"departure_date": "2000-01-01", "capacity": "7"}, page).status_code == 400      # past
    assert dpost(director, page, {"departure_date": D(402), "capacity": "0"}, page).status_code == 400
    assert dpost(director, f"/director/slots/{sid}/update", {"departure_date": D(401), "capacity": "9"}, page).status_code == 302
    assert sql(app, "SELECT departure_date, capacity, is_open FROM package_slots WHERE slot_id=%s", (sid,))[0][1:] == (9, 0)
    assert dpost(director, f"/director/slots/{sid}/delete", page=page).status_code == 302
    assert sql(app, "SELECT COUNT(*) FROM package_slots WHERE slot_id=%s", (sid,))[0][0] == 0

def test_slot_protection_when_booked(director, app):
    s = sql(app, "SELECT slot_id FROM bookings WHERE reference='CP-D4E5F6'")[0][0]        # 4 seats booked
    page = "/director/packages/3/slots"
    d = sql(app, "SELECT departure_date FROM package_slots WHERE slot_id=%s", (s,))[0][0].isoformat()
    dpost(director, f"/director/slots/{s}/update", {"departure_date": d, "capacity": "3", "is_open": "1"}, page)
    assert sql(app, "SELECT capacity FROM package_slots WHERE slot_id=%s", (s,))[0][0] != 3              # below booked seats
    dpost(director, f"/director/slots/{s}/update", {"departure_date": D(403), "capacity": "9", "is_open": "1"}, page)
    assert sql(app, "SELECT departure_date FROM package_slots WHERE slot_id=%s", (s,))[0][0].isoformat() == d  # date locked
    dpost(director, f"/director/slots/{s}/delete", page=page)
    assert sql(app, "SELECT COUNT(*) FROM package_slots WHERE slot_id=%s", (s,))[0][0] == 1                 # delete blocked
    dpost(director, f"/director/slots/{s}/update", {"departure_date": d, "capacity": "6"}, page)           # close it (is_open omitted)
    assert sql(app, "SELECT capacity, is_open FROM package_slots WHERE slot_id=%s", (s,))[0] == (6, 0)

def test_passenger_management(director, app):
    g = lambda q="": director.get("/director/passengers" + q).get_data(as_text=True)
    assert "Paimon Guide" in g() and "Aether Traveler" in g()
    assert "Aether Traveler" in g("?q=aether") and "Paimon" not in g("?q=aether")
    assert "Paimon Guide" in g("?booking=CP-D4E5F6") and "Aether" not in g("?booking=CP-D4E5F6")
    assert g("?q=%25").count("<tr>") == 2                       # header row + 'no records' row
    pid = sql(app, "SELECT passenger_id FROM passengers WHERE full_name='Paimon Guide'")[0][0]
    ep = f"/director/passengers/{pid}/edit"
    assert "Vegetarian" in director.get(ep).get_data(as_text=True)
    assert dpost(director, ep, {"full_name": "<b>Bad</b>", "birth_date": "2001-07-01", "nationality": "Filipino"}, ep).status_code == 400
    assert dpost(director, ep, {"full_name": "Paimon Updated", "birth_date": "2001-07-01", "nationality": "Filipino", "passport_no": "x1234567", "dietary_notes": ""}, ep).status_code == 302
    assert sql(app, "SELECT full_name, passport_no, dietary_notes FROM passengers WHERE passenger_id=%s", (pid,))[0] == ("Paimon Updated", "X1234567", None)
    assert dpost(director, f"/director/passengers/{pid}/delete", {"next": "//evil.com"}, "/director/passengers").headers["Location"].endswith("/director/passengers")
    assert sql(app, "SELECT COUNT(*) FROM passengers WHERE passenger_id=%s", (pid,))[0][0] == 0
    assert director.get(ep).status_code == 404

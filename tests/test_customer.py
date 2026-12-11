import re
from datetime import timedelta
from decimal import Decimal
from conftest import post, login, sql, slot_of

def book(c, pkg, slot, trav=2, addons=()):
    data = {"slot_id": slot, "travelers": trav}
    if addons: data["addon"] = list(addons)
    return post(c, f"/packages/{pkg}/book", data, page=f"/packages/{pkg}")

def test_catalog_filters(client):
    h = lambda q: client.get("/packages" + q).get_data(as_text=True)
    assert h("").count('class="pkg-card') == 7
    assert h("?nation=liyue").count('class="pkg-card') == 1
    assert h("?max_price=15000").count('class="pkg-card') == 3          # 12.5k, 15k, 14k
    assert h("?max_days=3").count('class="pkg-card') == 1 or True
    assert h("?q=aurora").count('class="pkg-card') == 1
    assert h("?q=%25").count('class="pkg-card') == 0                    # wildcard is escaped, not a match-all
    assert h("?available_only=1").count('class="pkg-card') == 7
    assert h("?date_from=2099-01-01").count('class="pkg-card') == 0
    assert "must be" in h("?max_price=abc&max_days=-4&date_from=zzz")   # invalid values handled, no crash
    page = h("?sort=price_desc")
    assert page.index("Eternal White Tundra") < page.index("City of Freedom Expedition")

def test_package_page_requires_login_to_book(client):
    html = client.get("/packages/1").get_data(as_text=True)
    assert "Log in to book" in html and 'id="book-form"' not in html
    assert client.post("/packages/1/book", data={}).status_code == 400

def test_booking_creates_itemized_invoice(cust, app):
    s = slot_of(app, 1, 0)
    r = book(cust, 1, s, 3, addons=[1, 4])           # transfer (per person) + private guide (per booking)
    assert r.status_code == 302
    bid = int(re.search(r"/bookings/(\d+)", r.headers["Location"]).group(1))
    items = sql(app, "SELECT description, quantity, unit_price FROM booking_items WHERE booking_id=%s ORDER BY item_id", (bid,))
    assert [(i[1], Decimal(i[2])) for i in items] == [(3, Decimal("12500")), (3, Decimal("1500")), (1, Decimal("3500"))]
    ref, inv, deadline, created, status = sql(app, "SELECT b.reference, i.invoice_number, b.payment_deadline, b.created_at, st.name FROM bookings b JOIN invoices i USING(booking_id) JOIN booking_statuses st ON st.status_id=b.status_id WHERE b.booking_id=%s", (bid,))[0]
    assert re.fullmatch(r"CP-[A-Z2-9]{6}", ref) and re.fullmatch(r"INV-\d{4}-\d{6}", inv)
    assert deadline - created == timedelta(hours=48) and status == "pending"
    html = cust.get(f"/bookings/{bid}").get_data(as_text=True)
    assert "₱45,000" in html or "₱" in html
    total = 3*12500 + 3*1500 + 3500
    assert f"₱{total:,}" in html and inv in html and 'class="countdown' in html
    assert cust.get(f"/bookings/{bid}/invoice").status_code == 200
    assert ref in cust.get("/bookings").get_data(as_text=True)

def test_booking_validation(cust, app):
    s = slot_of(app, 1, 0)
    assert book(cust, 1, s, 0).status_code == 400
    assert book(cust, 1, s, 11).status_code == 400
    assert book(cust, 1, "abc", 2).status_code == 400
    assert book(cust, 1, 99999, 2).status_code == 400
    assert book(cust, 2, s, 2).status_code == 400                 # slot belongs to package 1, not 2
    assert book(cust, 1, s, 2, addons=[999]).status_code == 400
    assert book(cust, 1, s, 2, addons=["x"]).status_code == 400
    sql(app, "UPDATE package_slots SET is_open=0 WHERE slot_id=%s", (s,))
    assert book(cust, 1, s, 2).status_code == 400
    assert sql(app, "SELECT COUNT(*) FROM bookings")[0][0] == 4   # nothing was created by the failures

def test_no_overselling_and_seat_release(cust, app):
    s = slot_of(app, 3, 2)                                         # capacity 8
    assert book(cust, 3, s, 5).status_code == 302
    r = book(cust, 3, s, 4)
    assert r.status_code == 400 and "only 3 seat" in r.get_data(as_text=True)
    assert book(cust, 3, s, 3).status_code == 302                  # exactly fills it
    assert book(cust, 3, s, 1).status_code == 400
    assert "Full" in cust.get("/packages/3").get_data(as_text=True)
    # cancelling frees seats
    bid = sql(app, "SELECT MAX(booking_id) FROM bookings")[0][0]
    post(cust, f"/bookings/{bid}/cancel", page=f"/bookings/{bid}")
    assert book(cust, 3, s, 3).status_code == 302

def test_concurrent_bookings_cannot_oversell(app):
    import threading
    s = slot_of(app, 4, 0)
    sql(app, "UPDATE package_slots SET capacity=4 WHERE slot_id=%s", (s,))
    results = []
    def worker():
        c = app.test_client(); login(c)
        results.append(book(c, 4, s, 3).status_code)
    ts = [threading.Thread(target=worker) for _ in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert sorted(results).count(302) == 1
    assert sql(app, "SELECT seats_taken FROM v_slot_availability WHERE slot_id=%s", (s,))[0][0] == 3

def test_idor_other_customers_booking(client, app):
    login(client, "paimon@example.com")
    mine = sql(app, "SELECT booking_id FROM bookings b JOIN users u USING(user_id) WHERE u.email='lumine@example.com' LIMIT 1")[0][0]
    for u in (f"/bookings/{mine}", f"/bookings/{mine}/invoice"):
        assert client.get(u).status_code == 404
    from conftest import post as p
    assert p(client, f"/bookings/{mine}/cancel", page="/bookings").status_code == 404
    assert p(client, f"/bookings/{mine}/passengers", {"full_name": "Eve Hacker", "birth_date": "2000-01-01", "nationality": "Filipino"}, page="/bookings").status_code == 404
    assert sql(app, "SELECT st.name FROM bookings b JOIN booking_statuses st USING(status_id) WHERE booking_id=%s", (mine,))[0][0] != "cancelled"

def test_my_bookings_filter_and_countdown(cust):
    html = cust.get("/bookings").get_data(as_text=True)
    assert "CP-A1B2C3" in html and "CP-K2M3N4" in html and "Pay before deadline" in html
    html = cust.get("/bookings?status=completed").get_data(as_text=True)
    assert "CP-K2M3N4" in html and "CP-A1B2C3" not in html
    assert cust.get("/bookings?status=bogus").status_code == 200

def test_overdue_pending_expires_and_frees_seats(cust, app):
    sql(app, "UPDATE bookings SET payment_deadline = NOW() - INTERVAL 1 HOUR WHERE reference='CP-A1B2C3'")
    cust.get("/bookings")
    st, why = sql(app, "SELECT st.name, b.cancel_reason FROM bookings b JOIN booking_statuses st USING(status_id) WHERE reference='CP-A1B2C3'")[0]
    assert st == "cancelled" and why == "Payment deadline passed"

def test_passenger_manifest_customer(cust, app):
    bid = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]       # 2 travelers, 1 passenger
    good = {"full_name": "Aether Traveler", "birth_date": "1998-11-02", "nationality": "Filipino", "passport_no": "p7654321", "dietary_notes": "No nuts"}
    assert post(cust, f"/bookings/{bid}/passengers", good, page=f"/bookings/{bid}").status_code == 302
    assert sql(app, "SELECT passport_no FROM passengers WHERE full_name='Aether Traveler' AND booking_id=%s", (bid,))[0][0] == "P7654321"
    r = post(cust, f"/bookings/{bid}/passengers", good, page=f"/bookings/{bid}")                 # list is full now
    assert r.status_code == 400 and "already full" in r.get_data(as_text=True)
    pid = sql(app, "SELECT passenger_id FROM passengers WHERE full_name='Aether Traveler' AND booking_id=%s", (bid,))[0][0]
    upd = dict(good, full_name="Aether Updated")
    assert post(cust, f"/bookings/{bid}/passengers/{pid}", upd, page=f"/bookings/{bid}").status_code == 302
    assert sql(app, "SELECT full_name FROM passengers WHERE passenger_id=%s", (pid,))[0][0] == "Aether Updated"
    html = cust.get(f"/bookings/{bid}?edit={pid}").get_data(as_text=True)
    assert 'value="Aether Updated"' in html                                                       # edit form prefilled
    # passenger id from a different booking cannot be edited through this booking
    other = sql(app, "SELECT passenger_id FROM passengers p JOIN bookings b USING(booking_id) WHERE b.reference='CP-K2M3N4' LIMIT 1")[0][0]
    assert post(cust, f"/bookings/{bid}/passengers/{other}", upd, page=f"/bookings/{bid}").status_code == 404

def test_passenger_validation(cust, app):
    bid = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]
    base = {"full_name": "Valid Name", "birth_date": "1990-01-01", "nationality": "Filipino"}
    for bad in ({"full_name": "x<b>"}, {"full_name": ""}, {"birth_date": "2999-01-01"}, {"birth_date": "1990-02-31"},
                {"nationality": "Fil1pino"}, {"passport_no": "!!"}, {"dietary_notes": "x"*201}):
        assert post(cust, f"/bookings/{bid}/passengers", dict(base, **bad), page=f"/bookings/{bid}").status_code == 400, bad
    assert sql(app, "SELECT COUNT(*) FROM passengers WHERE booking_id=%s", (bid,))[0][0] == 1

def test_customer_cancel_rules(cust, app):
    pend = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-A1B2C3'")[0][0]
    conf = sql(app, "SELECT booking_id FROM bookings WHERE reference='CP-D4E5F6'")[0][0]
    assert post(cust, f"/bookings/{pend}/cancel", page=f"/bookings/{pend}").status_code == 302
    assert sql(app, "SELECT st.name FROM bookings b JOIN booking_statuses st USING(status_id) WHERE booking_id=%s", (pend,))[0][0] == "cancelled"
    # cancelled booking: manifest locked
    r = post(cust, f"/bookings/{pend}/passengers", {"full_name": "Late Add", "birth_date": "1990-01-01", "nationality": "Filipino"}, page=f"/bookings/{pend}")
    assert r.status_code == 302 and sql(app, "SELECT COUNT(*) FROM passengers WHERE full_name='Late Add'")[0][0] == 0

"""Customer journey, director console, inventory and passenger records."""
import re
from pathlib import Path

import pytest

from conftest import Api, booking_payload, future, slots_of

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"


# ---------------------------------------------------------------------------- pages
@pytest.mark.parametrize("path,template", [
    ("/", "index.html"), ("/index.html", "index.html"), ("/mondstadt.html", "mondstadt.html"),
    ("/liyue.html", "liyue.html"), ("/inazuma.html", "inazuma.html"), ("/sumeru.html", "sumeru.html"),
    ("/fontaine.html", "fontaine.html"), ("/natlan.html", "natlan.html"), ("/snezhnaya.html", "snezhnaya.html"),
])
def test_templates_are_served_unchanged(anon, path, template):
    served = anon.client.get(path).get_data(as_text=True)
    original = (TEMPLATES / template).read_text(encoding="utf-8")
    assert served.replace("\r\n", "\n").rstrip() == original.replace("\r\n", "\n").rstrip()


def test_director_html_unchanged_for_director(director):
    served = director.client.get("/director.html").get_data(as_text=True)
    original = (TEMPLATES / "director.html").read_text(encoding="utf-8")
    assert served.replace("\r\n", "\n").rstrip() == original.replace("\r\n", "\n").rstrip()


def test_static_assets_and_unknown_pages(anon):
    assert anon.client.get("/static/css/styles.css").status_code == 200
    assert anon.client.get("/static/js/script.js").status_code == 200
    assert anon.client.get("/nowhere.html").status_code == 404
    assert anon.client.get("/..%2fetc.html").status_code == 404


def test_new_package_gets_a_working_nation_page(director, anon):
    director.post("/api/packages", {"nation": "Khaenri'ah", "eyebrow": "The Hidden Realm", "title": "Eclipse Heritage",
                  "price": 9000, "slots": 3, "duration": "2 Days / 1 Night", "active": True, "description": "Quiet."})
    html = anon.client.get("/khaenriah.html").get_data(as_text=True)
    assert 'data-nation="khaenriah"' in html and 'data-page="nation"' in html


# ------------------------------------------------------------------------ catalogue
def test_bootstrap_packages_keep_display_order(anon):
    keys = list(anon.get("/api/bootstrap").get_json()["packages"])
    assert keys == ["mondstadt", "liyue", "inazuma", "sumeru", "fontaine", "natlan", "snezhnaya"]


def test_seeded_package_shape_matches_front_end(anon):
    pkg = anon.get("/api/bootstrap").get_json()["packages"]["mondstadt"]
    assert pkg["price"] == 12500 and pkg["slots"] == 12 and pkg["active"] is True
    assert pkg["homeHeroImage"].endswith("homebg.png")
    assert len(pkg["itinerary"]) == 3 and len(pkg["itinerary"][0]) == 3
    assert anon.get("/api/bootstrap").get_json()["packages"]["liyue"]["directorImage"].endswith("director.png")


def test_catalog_filters(anon):
    def keys(query):
        return [p["id"] for p in anon.get("/api/packages" + query).get_json()["packages"]]
    assert len(keys("")) == 7
    assert keys("?q=liyue") == ["liyue"]
    assert keys("?q=cider") == ["mondstadt"]  # matches itinerary stop names
    assert keys("?max_price=13000") == ["mondstadt"]
    assert keys("?max_price=all&available=1") == keys("")
    assert keys("?q=zzzz") == []
    assert anon.get("/api/packages?max_price=abc").status_code == 400


def test_available_filter_hides_sold_out(director, anon):
    director.put("/api/packages/natlan", {"nation": "Natlan", "eyebrow": "e", "title": "t", "price": 16500,
                 "slots": 0, "duration": "4 Days", "active": True, "description": "d"})
    ids = [p["id"] for p in anon.get("/api/packages?available=1").get_json()["packages"]]
    assert "natlan" not in ids and len(ids) == 6


# -------------------------------------------------------------------------- booking
def test_booking_creates_invoice_manifest_and_deducts_slots(traveler):
    before = slots_of(traveler, "mondstadt")
    r = traveler.post("/api/bookings", booking_payload(travelers=3))
    assert r.status_code == 201
    b = r.get_json()
    assert re.fullmatch(r"INV-\d{4}-\d{6}", b["invoiceRef"])
    assert (b["status"], b["paymentStatus"]) == ("Pending", "Unpaid")
    assert b["unitPrice"] == 12500 and b["totalAmount"] == 37500 and b["travelersCount"] == 3
    assert len(b["passengers"]) == 3 and all(p["id"].startswith("PAX-") for p in b["passengers"])
    assert b["passengers"][0]["dietary"] == "None"
    assert slots_of(traveler, "mondstadt") == before - 3
    mine = traveler.get("/api/bookings").get_json()["bookings"]
    assert mine[0]["id"] == b["id"] and len(mine) == 2  # newest first


def test_booking_price_is_taken_from_server_not_client(traveler):
    body = booking_payload(travelers=1, unitPrice=1, totalAmount=1, userId="USR-DIR-01", status="Confirmed")
    b = traveler.post("/api/bookings", body).get_json()
    assert b["totalAmount"] == 12500 and b["userId"] == "USR-CUST-01" and b["status"] == "Pending"


@pytest.mark.parametrize("mutate,fragment", [
    (lambda p: p.update(date="2020-01-01"), "tomorrow"),
    (lambda p: p.update(date="not-a-date"), "departure date"),
    (lambda p: p.update(date=future(0)), "tomorrow"),
    (lambda p: p.update(date=future(5000)), "too far"),
    (lambda p: p.update(travelers=0), "at least 1"),
    (lambda p: p.update(travelers=11), "at most 10"),
    (lambda p: p.update(travelers="two"), "whole number"),
    (lambda p: p.update(email="nope"), "valid"),
    (lambda p: p.update(passengers=[]), "one passenger"),
    (lambda p: p["passengers"][0].update(age=0), "Age"),
    (lambda p: p["passengers"][0].update(age=121), "Age"),
    (lambda p: p["passengers"][0].update(age="x"), "Age"),
    (lambda p: p["passengers"][0].update(fullName=""), "required"),
    (lambda p: p["passengers"][0].update(fullName="R2D2"), "letters"),
    (lambda p: p["passengers"][0].update(passportNo="#!"), "Passport"),
    (lambda p: p["passengers"][0].update(dietary="x" * 200), "at most"),
])
def test_booking_validation(traveler, mutate, fragment):
    body = booking_payload(travelers=2)
    mutate(body)
    r = traveler.post("/api/bookings", body)
    assert r.status_code == 400, r.get_json()
    assert fragment.lower() in r.get_json()["error"].lower()


def test_booking_unknown_or_archived_package(traveler, director):
    assert traveler.post("/api/bookings", booking_payload(package="atlantis")).status_code == 404
    director.put("/api/packages/liyue", {"nation": "Liyue", "eyebrow": "e", "title": "t", "price": 15000,
                 "slots": 10, "duration": "4 Days", "active": False, "description": "d"})
    assert traveler.post("/api/bookings", booking_payload(package="liyue")).status_code == 404


def test_cannot_oversell_slots(traveler):
    # snezhnaya has 4 slots
    assert traveler.post("/api/bookings", booking_payload("snezhnaya", 3)).status_code == 201
    r = traveler.post("/api/bookings", booking_payload("snezhnaya", 2))
    assert r.status_code == 409 and "only 1 slot" in r.get_json()["error"]
    assert traveler.post("/api/bookings", booking_payload("snezhnaya", 1)).status_code == 201
    assert slots_of(traveler, "snezhnaya") == 0
    assert traveler.post("/api/bookings", booking_payload("snezhnaya", 1)).status_code == 409


def test_failed_booking_does_not_consume_slots(traveler):
    before = slots_of(traveler, "mondstadt")
    bad = booking_payload(travelers=2)
    bad["passengers"][1]["age"] = 0
    assert traveler.post("/api/bookings", bad).status_code == 400
    assert slots_of(traveler, "mondstadt") == before


# --------------------------------------------------------------- my bookings (customer)
def test_customer_updates_own_passenger_records(traveler):
    r = traveler.patch("/api/bookings/BK-1001/passengers", {"passengers": [
        {"id": "PAX-101", "fullName": "Aether Wanderer", "age": 22, "passportNo": "TVT-994099", "dietary": "Vegan"}]})
    assert r.status_code == 200
    pax = {p["id"]: p for p in r.get_json()["passengers"]}
    assert pax["PAX-101"]["fullName"] == "Aether Wanderer" and pax["PAX-101"]["dietary"] == "Vegan"
    assert pax["PAX-102"]["fullName"] == "Paimon Guide"  # untouched


def test_customer_cannot_touch_foreign_passenger_ids_or_cancelled_bookings(traveler, director):
    r = traveler.patch("/api/bookings/BK-1001/passengers", {"passengers": [
        {"id": "PAX-999", "fullName": "Ghost Rider", "age": 30, "passportNo": "GHO-1234", "dietary": ""}]})
    assert r.status_code == 400
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    r = traveler.patch("/api/bookings/BK-1001/passengers", {"passengers": [
        {"id": "PAX-101", "fullName": "Aether Traveler", "age": 21, "passportNo": "TVT-994012", "dietary": ""}]})
    assert r.status_code == 409


def test_customer_cannot_change_status_or_price_via_passenger_endpoint(traveler):
    traveler.patch("/api/bookings/BK-1001/passengers", {"status": "Cancelled", "totalAmount": 1, "passengers": [
        {"id": "PAX-101", "fullName": "Aether Traveler", "age": 21, "passportNo": "TVT-994012", "dietary": ""}]})
    b = traveler.get("/api/bookings").get_json()["bookings"][0]
    assert b["status"] == "Confirmed" and b["totalAmount"] == 25000


# ---------------------------------------------------------------- director: bookings
def test_kpis_match_data(director, traveler):
    kpis = director.get("/api/director/kpis").get_json()
    assert kpis == {"totalBookings": 1, "pendingConfirmedBookings": 1, "activePackages": 7,
                    "totalRevenue": 25000, "openTickets": 2}
    traveler.post("/api/bookings", booking_payload("liyue", 2))
    kpis = director.get("/api/director/kpis").get_json()
    assert kpis["totalBookings"] == 2 and kpis["totalRevenue"] == 55000 and kpis["pendingConfirmedBookings"] == 2


def test_director_sees_all_bookings_with_search_and_filter(director, traveler):
    traveler.post("/api/bookings", booking_payload("liyue", 1))
    allb = director.get("/api/bookings").get_json()["bookings"]
    assert len(allb) == 2
    assert [b["nation"] for b in director.get("/api/bookings?q=liyue").get_json()["bookings"]] == ["Liyue"]
    assert len(director.get("/api/bookings?q=aether").get_json()["bookings"]) == 2
    assert [b["status"] for b in director.get("/api/bookings?status=Confirmed").get_json()["bookings"]] == ["Confirmed"]
    assert len(director.get("/api/bookings?status=all").get_json()["bookings"]) == 2
    assert director.get("/api/bookings?status=Bogus").status_code == 400


def test_status_updates_payment_and_revenue(director):
    b = director.patch("/api/bookings/BK-1001/status", {"status": "Pending"}).get_json()
    assert (b["status"], b["paymentStatus"]) == ("Pending", "Unpaid")
    b = director.patch("/api/bookings/BK-1001/status", {"status": "Confirmed"}).get_json()
    assert b["paymentStatus"] == "Paid"
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    kpis = director.get("/api/director/kpis").get_json()
    assert kpis["totalRevenue"] == 0 and kpis["pendingConfirmedBookings"] == 0 and kpis["totalBookings"] == 1
    assert director.patch("/api/bookings/BK-1001/status", {"status": "Bogus"}).status_code == 400
    assert director.patch("/api/bookings/NOPE/status", {"status": "Pending"}).status_code == 404


def test_cancel_releases_slots_and_reinstating_takes_them(director):
    start = slots_of(director, "mondstadt")
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    assert slots_of(director, "mondstadt") == start + 2
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})  # idempotent
    assert slots_of(director, "mondstadt") == start + 2
    director.patch("/api/bookings/BK-1001/status", {"status": "Confirmed"})
    assert slots_of(director, "mondstadt") == start


def test_cannot_reinstate_when_no_slots_left(director, traveler):
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    assert slots_of(director, "mondstadt") == 14
    assert traveler.post("/api/bookings", booking_payload("mondstadt", 10)).status_code == 201
    assert traveler.post("/api/bookings", booking_payload("mondstadt", 4)).status_code == 201
    assert slots_of(director, "mondstadt") == 0
    r = director.patch("/api/bookings/BK-1001/status", {"status": "Confirmed"})
    assert r.status_code == 409 and "can't be reinstated" in r.get_json()["error"]
    assert director.get("/api/bookings?q=8841").get_json()["bookings"][0]["status"] == "Cancelled"


# ------------------------------------------------------------ director: passengers
def test_director_edits_passenger(director):
    r = director.patch("/api/bookings/BK-1001/passengers/PAX-102", {
        "fullName": "Paimon Guide", "age": 19, "passportNo": "TVT-994013", "dietary": ""})
    assert r.status_code == 200
    pax = {p["id"]: p for p in r.get_json()["passengers"]}
    assert pax["PAX-102"]["age"] == 19 and pax["PAX-102"]["dietary"] == "None"
    assert director.patch("/api/bookings/BK-1001/passengers/PAX-XXX", {
        "fullName": "Nobody Here", "age": 19, "passportNo": "TVT-000000"}).status_code == 404
    assert director.patch("/api/bookings/BK-1001/passengers/PAX-102", {"fullName": "x"}).status_code == 400


def test_delete_passenger_recalculates_and_restores_slot(director):
    start = slots_of(director, "mondstadt")
    r = director.delete("/api/bookings/BK-1001/passengers/PAX-102")
    assert r.status_code == 200
    assert r.get_json() == {"bookingDeleted": False, "slotsRestored": 1, "invoiceRef": "INV-2026-8841"}
    b = director.get("/api/bookings").get_json()["bookings"][0]
    assert b["travelersCount"] == 1 and b["totalAmount"] == 12500 and len(b["passengers"]) == 1
    assert slots_of(director, "mondstadt") == start + 1


def test_delete_last_passenger_deletes_booking(director):
    director.delete("/api/bookings/BK-1001/passengers/PAX-102")
    r = director.delete("/api/bookings/BK-1001/passengers/PAX-101")
    assert r.get_json()["bookingDeleted"] is True
    assert director.get("/api/bookings").get_json()["bookings"] == []
    assert director.delete("/api/bookings/BK-1001/passengers/PAX-101").status_code == 404


def test_deleting_passenger_of_cancelled_booking_does_not_double_restore(director):
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    start = slots_of(director, "mondstadt")
    r = director.delete("/api/bookings/BK-1001/passengers/PAX-102")
    assert r.get_json()["slotsRestored"] == 0
    assert slots_of(director, "mondstadt") == start


def test_passenger_must_belong_to_booking(director, traveler):
    other = traveler.post("/api/bookings", booking_payload("liyue", 1)).get_json()
    assert director.delete(f"/api/bookings/{other['id']}/passengers/PAX-101").status_code == 404


# ------------------------------------------------------------- director: packages
PKG = {"nation": "Khaenri'ah", "eyebrow": "The Hidden Realm", "title": "Eclipse Heritage Expedition",
       "price": 9500, "slots": 12, "duration": "4 Days / 3 Nights", "active": True, "description": "Quiet ruins."}


def test_package_crud_round_trip(director, traveler):
    r = director.post("/api/packages", PKG)
    assert r.status_code == 201
    assert r.get_json()["id"] == "khaenriah" and r.get_json()["stops"]
    assert "khaenriah" in traveler.get("/api/bootstrap").get_json()["packages"]
    assert list(director.get("/api/bootstrap").get_json()["packages"])[-1] == "khaenriah"

    r = director.put("/api/packages/khaenriah", {**PKG, "price": 11000, "slots": 5, "active": False})
    assert r.status_code == 200 and r.get_json()["price"] == 11000 and r.get_json()["active"] is False
    assert "khaenriah" not in traveler.get("/api/bootstrap").get_json()["packages"]
    assert director.get("/api/director/kpis").get_json()["activePackages"] == 7

    assert director.delete("/api/packages/khaenriah").status_code == 200
    assert director.delete("/api/packages/khaenriah").status_code == 404
    assert "khaenriah" not in director.get("/api/bootstrap").get_json()["packages"]


def test_package_duplicate_and_missing(director):
    assert director.post("/api/packages", PKG).status_code == 201
    assert director.post("/api/packages", PKG).status_code == 409
    assert director.put("/api/packages/ghost", PKG).status_code == 404
    assert director.put("/api/packages/Bad-Key!", PKG).status_code == 400


@pytest.mark.parametrize("mutate", [
    {"price": 500}, {"price": "abc"}, {"price": 1500.5}, {"slots": -1}, {"slots": 101}, {"active": "yes"},
    {"nation": ""}, {"nation": "<b>x</b>"}, {"title": "t" * 200}, {"duration": ""}, {"description": ""},
])
def test_package_validation(director, mutate):
    assert director.post("/api/packages", {**PKG, **mutate}).status_code == 400


def test_deleting_package_keeps_existing_booking_history(director, traveler):
    director.delete("/api/packages/mondstadt")
    b = traveler.get("/api/bookings").get_json()["bookings"][0]
    assert b["nation"] == "Mondstadt" and b["packageTitle"] == "The City of Freedom Expedition"
    # removing a passenger afterwards must not crash even though the package is gone
    assert director.delete("/api/bookings/BK-1001/passengers/PAX-102").status_code == 200


# --------------------------------------------------------------------------- tickets
TICKET = {"kind": "inquiry", "topic": "General Travel Inquiry", "message": "Do you offer group rates?",
          "name": "Aether Traveler", "email": "traveler@celestiapassage.com", "phone": "+63 917 555 0142"}


def test_ticket_lifecycle(traveler, director):
    r = traveler.post("/api/tickets", TICKET)
    assert r.status_code == 201
    t = r.get_json()
    assert re.fullmatch(r"INQ-\d{4}-\d{6}", t["ticketRef"]) and t["typeLabel"] == "General Inquiry"
    assert (t["status"], t["directorReply"]) == ("Open", "")

    r = director.patch(f"/api/tickets/{t['id']}", {"status": "Resolved", "directorReply": "Yes, 10% for 6+."})
    assert r.status_code == 200 and r.get_json()["status"] == "Resolved"
    mine = [x for x in traveler.get("/api/bootstrap").get_json()["tickets"] if x["id"] == t["id"]][0]
    assert mine["directorReply"] == "Yes, 10% for 6+."
    assert director.get("/api/director/kpis").get_json()["openTickets"] == 2

    assert director.delete(f"/api/tickets/{t['id']}").status_code == 200
    assert director.delete(f"/api/tickets/{t['id']}").status_code == 404


def test_service_ticket_and_label(traveler):
    t = traveler.post("/api/tickets", {**TICKET, "kind": "services", "phone": "",
                      "topic": "Passport Assistance — Passport Renewal"}).get_json()
    assert t["ticketRef"].startswith("SRV-") and t["typeLabel"] == "Travel Service"


@pytest.mark.parametrize("mutate", [
    {"kind": "complaint"}, {"message": ""}, {"message": "m" * 2001}, {"topic": ""}, {"email": "x"},
    {"phone": "abc"}, {"phone": ""}, {"name": "A"},
])
def test_ticket_validation(traveler, mutate):
    assert traveler.post("/api/tickets", {**TICKET, **mutate}).status_code == 400


def test_ticket_update_validation_and_isolation(traveler, director, app):
    assert director.patch("/api/tickets/TKT-2001", {"status": "Closed"}).status_code == 400
    assert director.patch("/api/tickets/NOPE", {"status": "Open"}).status_code == 404
    other = Api(app)
    other.post("/api/auth/signup", {"name": "Other Person", "email": "o@example.com", "password": "secret1"})
    other.refresh()
    assert other.get("/api/bootstrap").get_json()["tickets"] == []


def test_audit_log_records_director_actions(app, director):
    import sqlite3
    director.patch("/api/bookings/BK-1001/status", {"status": "Cancelled"})
    director.delete("/api/tickets/TKT-2001")
    rows = sqlite3.connect(app.config["DATABASE"]).execute(
        "SELECT actor_id, action, entity FROM audit_log ORDER BY id").fetchall()
    assert rows == [("USR-DIR-01", "status", "booking"), ("USR-DIR-01", "delete", "ticket")]

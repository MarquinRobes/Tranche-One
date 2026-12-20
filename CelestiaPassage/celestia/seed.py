"""Demo data (same content the prototype shipped with in the browser)."""
import json
from datetime import date, timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

from . import repository as repo
from .db import transaction

SEED_PACKAGES = Path(__file__).with_name("seed_packages.json")


def seed_if_empty(app):
    with app.app_context(), transaction() as db:
        if db.execute("SELECT COUNT(*) FROM packages").fetchone()[0] == 0:
            _seed_packages(db)
        if app.config["SEED_DEMO_DATA"] and db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            _seed_demo(db, app.config)


def _seed_packages(db):
    for key, p in json.loads(SEED_PACKAGES.read_text(encoding="utf-8")).items():
        repo.insert_package(
            db, key,
            {"nation": p["nation"], "eyebrow": p["eyebrow"], "title": p["title"],
             "description": p["description"], "price": p["price"], "duration": p["duration"],
             "slots": p["slots"], "active": p.get("active", True)},
            image=p["image"], color=p["color"], stops=p["stops"], itinerary=p["itinerary"],
            hero_image=p.get("homeHeroImage"), director_image=p.get("directorImage"),
        )


def _seed_demo(db, config):
    repo.insert_user(db, "Travel Director", config["DIRECTOR_EMAIL"].lower(),
                     generate_password_hash(config["DIRECTOR_PASSWORD"], method=config["PASSWORD_HASH_METHOD"]), "director", "USR-DIR-01")
    repo.insert_user(db, "Aether Traveler", "traveler@celestiapassage.com",
                     generate_password_hash("traveler123", method=config["PASSWORD_HASH_METHOD"]), "customer", "USR-CUST-01")

    travel_date = (date.today() + timedelta(days=18)).isoformat()
    repo.insert_booking(db, {
        "id": "BK-1001", "invoice_ref": "INV-2026-8841", "user_id": "USR-CUST-01",
        "customer_name": "Aether Traveler", "customer_email": "traveler@celestiapassage.com",
        "package_key": "mondstadt", "package_title": "The City of Freedom Expedition",
        "nation": "Mondstadt", "travel_date": travel_date, "travelers_count": 2,
        "unit_price": 12500, "total_amount": 25000, "status": "Confirmed", "payment_status": "Paid",
    }, [
        {"id": "PAX-101", "fullName": "Aether Traveler", "age": 21, "passportNo": "TVT-994012", "dietary": "None"},
        {"id": "PAX-102", "fullName": "Paimon Guide", "age": 18, "passportNo": "TVT-994013",
         "dietary": "Sweet Madame preference"},
    ])
    # The demo booking holds 2 travelers, so the inventory must reflect that.
    repo.take_slots(db, "mondstadt", 2)
    repo.insert_ticket(db, {
        "id": "TKT-2001", "ticket_ref": "INQ-2026-4109", "kind": "inquiry", "type_label": "General Inquiry",
        "user_id": "USR-CUST-01", "name": "Aether Traveler", "email": "traveler@celestiapassage.com",
        "phone": "+63 917 555 0142", "topic": "Custom Itinerary & Pace",
        "message": "Can we add an extra half-day around Windrise for photography and request vegetarian meals for two travelers?",
        "status": "Open",
    })
    repo.insert_ticket(db, {
        "id": "TKT-2002", "ticket_ref": "SRV-2026-7320", "kind": "services", "type_label": "Travel Service",
        "user_id": "USR-CUST-01", "name": "Aether Traveler", "email": "traveler@celestiapassage.com",
        "phone": "+63 917 555 0142", "topic": "Passport Assistance — Passport Renewal",
        "message": "Travelling to Fontaine next month; need guidance on document checklist and appointment timing.",
        "status": "In Progress",
        "director_reply": "We have prepared your Fontaine entry & renewal checklist and will message you today with slot options.",
    })

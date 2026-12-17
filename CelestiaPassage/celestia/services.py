"""Business rules. Each function is one atomic unit of work."""
import sqlite3

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from . import repository as repo
from .db import transaction
from .errors import ConflictError, ForbiddenError, NotFoundError, ValidationError

PAYMENT_FOR_STATUS = {"Pending": "Unpaid", "Confirmed": "Paid", "Cancelled": "Voided"}
# Used to burn the same CPU time when an email is unknown (stops user enumeration by timing).
_DUMMY_HASH = generate_password_hash("not-a-real-password")

DEFAULT_PACKAGE_IMAGE = "../static/images/mondstadt.webp"
DEFAULT_PACKAGE_COLOR = "#287d73"
DEFAULT_STOPS = ["Central Landmark", "Scenic Overlook", "Cultural District"]
DEFAULT_ITINERARY = [["Arrival & Orientation", "Guided welcome tour.", "../static/images/cath.webp"]]


# ------------------------------------------------------------------------ accounts
def register_customer(data):
    with transaction() as db:
        if repo.get_user_by_email(db, data["email"]):
            raise ConflictError("An account with this email already exists. Please log in instead.", "email")
        user_id = repo.insert_user(db, data["name"], data["email"],
                                   generate_password_hash(data["password"], method=current_app.config["PASSWORD_HASH_METHOD"]),
                                   "customer")
        return repo.get_user(db, user_id)


def authenticate(db, email, password):
    user = repo.get_user_by_email(db, email)
    stored = user["password_hash"] if user else _DUMMY_HASH
    valid = check_password_hash(stored, password)
    return user if (user and valid) else None


# ------------------------------------------------------------------------- bookings
def create_booking(user, payload):
    if user["role"] != "customer":
        raise ForbiddenError("Only traveler accounts can reserve journeys.")
    with transaction() as db:
        package = repo.get_package(db, payload["package_key"])
        if not package or not package["active"]:
            raise NotFoundError("That journey is no longer available.", "package")
        count = payload["travelers"]
        if not repo.take_slots(db, package["pkg_key"], count):
            raise ConflictError(
                f"Sorry, only {package['slots']} slot(s) remain for this destination.", "travelers")
        booking = {
            "user_id": user["id"],
            "customer_name": payload["name"],
            "customer_email": payload["email"],
            "package_key": package["pkg_key"],
            "package_title": package["title"],
            "nation": package["nation"],
            "travel_date": payload["travel_date"],
            "travelers_count": count,
            "unit_price": package["price"],
            "total_amount": package["price"] * count,
        }
        for _attempt in range(8):
            booking["id"] = repo.new_id("BK")
            booking["invoice_ref"] = repo.new_reference("INV")
            try:
                repo.insert_booking(db, booking, payload["passengers"])
                break
            except sqlite3.IntegrityError as exc:
                if "bookings.id" not in str(exc) and "invoice_ref" not in str(exc):
                    raise
        else:
            raise ConflictError("Could not generate an invoice reference. Please try again.")
        return repo.get_booking(db, booking["id"])


def _owned_booking(db, user, booking_id):
    booking = repo.get_booking(db, booking_id)
    # 404 (not 403) so other customers' booking ids can't be probed.
    if not booking or (user["role"] != "director" and booking["user_id"] != user["id"]):
        raise NotFoundError("Booking not found.")
    return booking


def update_my_passengers(user, booking_id, updates):
    with transaction() as db:
        booking = _owned_booking(db, user, booking_id)
        if booking["status"] == "Cancelled":
            raise ConflictError("Cancelled bookings can no longer be edited.")
        known = {px["id"] for px in booking["passengers"]}
        if any(u["id"] not in known for u in updates):
            raise ValidationError("One or more passenger records do not belong to this booking.", "passengers")
        for update in updates:
            repo.update_passenger(db, booking_id, update)
        return repo.get_booking(db, booking_id)


def set_booking_status(actor, booking_id, status):
    with transaction() as db:
        booking = repo.get_booking(db, booking_id)
        if not booking:
            raise NotFoundError("Booking not found.")
        previous = booking["status"]
        if previous != status:
            package = repo.get_package(db, booking["package_key"])
            count = booking["travelers_count"]
            if status == "Cancelled" and package:
                repo.return_slots(db, booking["package_key"], count)
            elif previous == "Cancelled" and package:
                if not repo.take_slots(db, booking["package_key"], count, require_active=False):
                    raise ConflictError(
                        f"Only {package['slots']} slot(s) remain, so this booking can't be reinstated.")
            repo.update_booking_status(db, booking_id, status, PAYMENT_FOR_STATUS[status])
            repo.write_audit(db, actor["id"], "status", "booking", booking_id, f"{previous} -> {status}")
        return repo.get_booking(db, booking_id)


def update_passenger_as_director(actor, booking_id, pax):
    with transaction() as db:
        booking = repo.get_booking(db, booking_id)
        if not booking or not repo.update_passenger(db, booking_id, pax):
            raise NotFoundError("Passenger record not found.")
        repo.write_audit(db, actor["id"], "update", "passenger", pax["id"], booking["invoice_ref"])
        return repo.get_booking(db, booking_id)


def delete_passenger_as_director(actor, booking_id, passenger_id):
    """Removes one traveler. Removing the last one deletes the booking. Slots go back
    to inventory unless the booking was already cancelled (cancelling released them)."""
    with transaction() as db:
        booking = repo.get_booking(db, booking_id)
        if not booking or passenger_id not in {px["id"] for px in booking["passengers"]}:
            raise NotFoundError("Passenger record not found.")
        restore = 0 if booking["status"] == "Cancelled" else 1
        package = repo.get_package(db, booking["package_key"])
        booking_deleted = len(booking["passengers"]) <= 1
        if booking_deleted:
            repo.delete_booking(db, booking_id)
        else:
            repo.delete_passenger(db, booking_id, passenger_id)
            repo.recalc_booking_totals(db, booking_id)
        if restore and package:
            repo.return_slots(db, booking["package_key"], restore)
        repo.write_audit(db, actor["id"], "delete", "booking" if booking_deleted else "passenger",
                         booking_id if booking_deleted else passenger_id, booking["invoice_ref"])
        return {
            "bookingDeleted": booking_deleted,
            "slotsRestored": restore if package else 0,
            "invoiceRef": booking["invoice_ref"],
        }


# -------------------------------------------------------------------------- packages
def create_package(actor, data):
    with transaction() as db:
        key = repo.slugify(data["nation"])
        if repo.slug_exists(db, key):
            raise ConflictError("A package for this nation already exists. Edit it instead.", "nation")
        repo.insert_package(db, key, data, image=DEFAULT_PACKAGE_IMAGE, color=DEFAULT_PACKAGE_COLOR,
                            stops=DEFAULT_STOPS, itinerary=DEFAULT_ITINERARY)
        repo.write_audit(db, actor["id"], "create", "package", key, data["title"])
        return repo.get_package(db, key)


def update_package(actor, key, data):
    with transaction() as db:
        if not repo.update_package(db, key, data):
            raise NotFoundError("Package not found.")
        repo.write_audit(db, actor["id"], "update", "package", key, data["title"])
        return repo.get_package(db, key)


def delete_package(actor, key):
    with transaction() as db:
        package = repo.get_package(db, key)
        if not package:
            raise NotFoundError("Package not found.")
        repo.delete_package(db, key)
        repo.write_audit(db, actor["id"], "delete", "package", key, package["title"])


# --------------------------------------------------------------------------- tickets
def create_ticket(user, data):
    if user["role"] != "customer":
        raise ForbiddenError("Only traveler accounts can submit requests.")
    prefix = "SRV" if data["kind"] == "services" else "INQ"
    ticket = {**data, "user_id": user["id"]}
    with transaction() as db:
        for _attempt in range(8):
            ticket["id"] = repo.new_id("TKT")
            ticket["ticket_ref"] = repo.new_reference(prefix)
            try:
                repo.insert_ticket(db, ticket)
                break
            except sqlite3.IntegrityError as exc:
                if "tickets.id" not in str(exc) and "ticket_ref" not in str(exc):
                    raise
        else:
            raise ConflictError("Could not generate a ticket reference. Please try again.")
        return repo.get_ticket(db, ticket["id"])


def update_ticket(actor, ticket_id, data):
    with transaction() as db:
        if not repo.update_ticket(db, ticket_id, data["status"], data["director_reply"]):
            raise NotFoundError("Ticket not found.")
        repo.write_audit(db, actor["id"], "update", "ticket", ticket_id, data["status"])
        return repo.get_ticket(db, ticket_id)


def delete_ticket(actor, ticket_id):
    with transaction() as db:
        ticket = repo.get_ticket(db, ticket_id)
        if not ticket:
            raise NotFoundError("Ticket not found.")
        repo.delete_ticket(db, ticket_id)
        repo.write_audit(db, actor["id"], "delete", "ticket", ticket_id, ticket["ticket_ref"])

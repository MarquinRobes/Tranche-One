"""Turns database rows into the camelCase JSON shapes the front-end already uses."""


def user_out(user):
    return {"id": user["id"], "name": user["name"], "email": user["email"], "role": user["role"]}


def package_out(p):
    out = {
        "id": p["pkg_key"],
        "nation": p["nation"],
        "eyebrow": p["eyebrow"],
        "title": p["title"],
        "description": p["description"],
        "stops": p["stops"],
        "price": p["price"],
        "duration": p["duration"],
        "slots": p["slots"],
        "active": p["active"],
        "image": p["image"],
        "color": p["color"],
        "itinerary": p["itinerary"],
    }
    if p.get("hero_image"):
        out["homeHeroImage"] = p["hero_image"]
    if p.get("director_image"):
        out["directorImage"] = p["director_image"]
    return out


def packages_out(packages):
    # A dict keeps the front-end's existing "packages[key]" access; insertion order = display order.
    return {p["pkg_key"]: package_out(p) for p in packages}


def passenger_out(px):
    return {
        "id": px["id"],
        "fullName": px["full_name"],
        "age": px["age"],
        "passportNo": px["passport_no"],
        "dietary": px["dietary"],
    }


def booking_out(b):
    return {
        "id": b["id"],
        "invoiceRef": b["invoice_ref"],
        "userId": b["user_id"],
        "customerName": b["customer_name"],
        "customerEmail": b["customer_email"],
        "packageKey": b["package_key"],
        "packageTitle": b["package_title"],
        "nation": b["nation"],
        "travelDate": b["travel_date"],
        "travelersCount": b["travelers_count"],
        "unitPrice": b["unit_price"],
        "totalAmount": b["total_amount"],
        "status": b["status"],
        "paymentStatus": b["payment_status"],
        "createdAt": b["created_at"],
        "passengers": [passenger_out(px) for px in b.get("passengers", [])],
    }


def ticket_out(t):
    return {
        "id": t["id"],
        "ticketRef": t["ticket_ref"],
        "kind": t["kind"],
        "typeLabel": t["type_label"],
        "userId": t["user_id"],
        "name": t["name"],
        "email": t["email"],
        "phone": t["phone"],
        "topic": t["topic"],
        "message": t["message"],
        "status": t["status"],
        "directorReply": t["director_reply"],
        "createdAt": t["created_at"],
        "updatedAt": t["updated_at"],
    }

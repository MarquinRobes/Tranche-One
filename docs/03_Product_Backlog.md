# Tranche 4 – Product backlog (updated)

Status: ✅ Done in this build. Priority: M = Must, S = Should.

| ID | User story | Acceptance criteria (short) | Pri | Status |
|---|---|---|---|---|
| T4-01 | As a customer I can create an account and log in | Validation errors shown; duplicate email rejected; hashed password; session works | M | ✅ |
| T4-02 | As a customer I am protected from brute force | 5 fails → 10 min lock; generic message | M | ✅ |
| T4-03 | As a visitor I can filter the package catalog | Nation / price / days / dates / search / open-seats / sort all work together | M | ✅ |
| T4-04 | As a visitor I see seats left per departure | Seats = capacity − non-cancelled travelers | M | ✅ |
| T4-05 | As a customer I can book with add-ons and see a live total | Estimate updates; server recomputes the real total | M | ✅ |
| T4-06 | As a customer I receive an invoice reference | INV-YYYY-######, line items, due date | M | ✅ |
| T4-07 | As the agency I never oversell a departure | Concurrent requests cannot exceed capacity | M | ✅ |
| T4-08 | As a customer I see My Bookings with countdown | Pending → time to pay; confirmed → days to departure | M | ✅ |
| T4-09 | As the agency, unpaid bookings expire | Past deadline → cancelled, seats freed | M | ✅ |
| T4-10 | As a customer I manage my passengers | Add up to traveler count; edit; validation | M | ✅ |
| T4-11 | As a customer I can cancel an unpaid booking | Pending only; seats released | S | ✅ |
| T4-12 | As the director I can sign in separately | Customer credentials rejected on director login and vice-versa | M | ✅ |
| T4-13 | As the director I see live KPIs | Total, pending, confirmed, active packages, revenue match the DB | M | ✅ |
| T4-14 | As the director I search/filter/sort the booking queue | By text, status, package, dates; paginated | M | ✅ |
| T4-15 | As the director I move bookings through statuses | Only valid transitions; audit entry | M | ✅ |
| T4-16 | As the director I manage packages | Create/read/update/delete (+deactivate); delete blocked if booked | M | ✅ |
| T4-17 | As the director I manage slots | Create/update/delete; capacity & date protected when booked | M | ✅ |
| T4-18 | As the director I manage passenger records | Search; update; delete | M | ✅ |
| T4-19 | As the owner the site resists SQLi/XSS/CSRF/IDOR | See test cases TC-60…TC-75 | M | ✅ |

### Backlog items changed from Tranche 3
* "Customer submits reservation request (name+email)" → replaced by T4-01, T4-05, T4-06 (account + itemized booking + invoice).
* "Director confirms booking via SQL" → replaced by T4-12…T4-15 (portal with login).
* New: T4-04, T4-07, T4-09, T4-10, T4-16…T4-18.
* Future: online payment gateway, email notifications, itinerary editor, customer profile page.

## Addendum – Contact modal
| ID | Story | Priority | Status |
|---|---|---|---|
| US-16 | As a visitor, I want to send a general inquiry so I can ask about custom trips. | Must | Done |
| US-17 | As a visitor, I want to request passport/document/lodging help so the agency can guide me. | Should | Done |
| US-18 | As a director, I want an Inquiries list so I can follow up and mark them handled. | Must | Done |

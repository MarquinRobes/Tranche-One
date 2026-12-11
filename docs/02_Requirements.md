# Tranche 4 – Requirements

## Functional requirements
| ID | Requirement | Role |
|---|---|---|
| FR-01 | Customer can register (name, email, optional phone, password ≥10 chars with letter+digit) and log in/out | Customer |
| FR-02 | Session expires after 30 min idle; session id is renewed at login; cookies HttpOnly + SameSite | All |
| FR-03 | Accounts lock for 10 min after 5 failed logins; error messages never reveal whether the email exists | All |
| FR-04 | Package catalog is filterable by search text, nation, max price, max days, departure date range, "open seats only", and sortable | Customer/Guest |
| FR-05 | Each package shows departures with capacity, seats left and status (Open / Almost full / Full / Closed) | Customer/Guest |
| FR-06 | Customer submits an itemized booking: slot, 1-10 travelers, optional add-ons; live estimate shown | Customer |
| FR-07 | System blocks overselling (seat check under a row lock) and rejects closed/past/invalid slots | System |
| FR-08 | Each booking gets a unique reference (CP-XXXXXX) and one invoice (INV-YYYY-######) with line items, issued/due time | System |
| FR-09 | Payment deadline = creation + 48 h; overdue pending bookings are auto-cancelled and their seats released | System |
| FR-10 | My Bookings lists own bookings with status filter, total, invoice no., passenger count and a live countdown (pending: time to pay; confirmed: time to departure) | Customer |
| FR-11 | Customer can add (up to traveler count) and edit passenger records while the booking is pending/confirmed | Customer |
| FR-12 | Customer can cancel a pending booking; printable invoice view | Customer |
| FR-13 | Director logs in through a separate director login | Director |
| FR-14 | Dashboard shows live KPIs: Total Bookings, Pending, Confirmed, Active Packages, Total Revenue | Director |
| FR-15 | Booking queue: search (reference, customer, email, invoice, package), filter (status, package, departure range), sort, paginate | Director |
| FR-16 | Director updates status: pending→confirmed/cancelled, confirmed→completed/cancelled; completed only on/after departure | Director |
| FR-17 | Package CRUD (title, nation, description, price, days/nights, image, stops, active flag); packages with bookings cannot be deleted (deactivate instead) | Director |
| FR-18 | Slot CRUD per package (date, capacity, open flag); capacity cannot drop below booked seats; booked slots cannot be moved/deleted | Director |
| FR-19 | Passenger records: search/filter, view, update, delete | Director |
| FR-20 | Audit log of director actions shown as Recent activity | Director |

## Security requirements (Tranche 4 §4)
| ID | Requirement | Implementation |
|---|---|---|
| SR-01 | **Prepared statements only** | Every query is a literal string executed through a server-side prepared cursor (`db.py`); values are bound parameters. Optional filters use `(%s IS NULL OR col = %s)`, so no SQL is ever concatenated. LIKE wildcards in user input are escaped. An AST test fails the build if SQL is built with f-strings, `+`, `%` or `.format()`. |
| SR-02 | **Input validation** | `validators.py` – type, length, range, allow-list/regex checks on every field, server-side; GET filters ignore bad values |
| SR-03 | **Output escaping (XSS)** | Jinja2 autoescape ON, no `\|safe`/`Markup`; JS never uses innerHTML for data; strict CSP (`script-src 'self'`, no inline script/style) |
| SR-04 | CSRF protection | Per-session token required on every POST |
| SR-05 | Access control | Role guard on every portal route; ownership check in the SQL of every customer booking query (no IDOR) |
| SR-06 | Password storage | Salted hash (werkzeug scrypt); never logged or displayed |
| SR-07 | Open-redirect safety | `next` accepts same-site relative paths only |
| SR-08 | Safe errors | Generic 400/403/404/500 pages, no stack traces |
| SR-09 | Headers | CSP, X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy, `Cache-Control: no-store` |

## Non-functional
NFR-01 MySQL/MariaDB utf8mb4, 3NF; NFR-02 all times stored in Asia/Manila local time; NFR-03 responsive, light/dark theme from Tranche 3; NFR-04 max request body 64 KB.

## Addendum – Contact modal
- **FR-16** Any visitor can open the "How may we assist you?" modal and send a **General inquiry** (name, phone, email, questions).
- **FR-17** Any visitor can send an **Other travel services** request (service category + dependent detail option: Passport / Travel documents / Lodging, name, phone, email, optional notes).
- **FR-18** The Director reviews inquiries (search, status/type filter, paging) and marks them Handled or reopens them; actions are audit-logged.
- Security: CSRF token, server-side validation with whitelists for service/detail, prepared statements, escaped output, per-email flood guard (5 per 10 minutes).

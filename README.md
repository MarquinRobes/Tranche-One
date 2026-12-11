# Celestia Passage – Tranche 4 (Python Flask + MySQL/MariaDB)

Customer portal + Director portal with role-based login, itemized bookings with invoices, slot inventory and passenger manifests.

## Folder layout
```
app.py  config.py  db.py  security.py  validators.py  services.py
auth.py  customer.py  director.py  initdb.py
database/schema.sql  database/seed.sql     (Tranche 4 schema + catalog data)
templates/   static/css (your styles.css + portal.css)   static/js/app.js
static/images/   <-- COPY YOUR EXISTING IMAGES HERE (mondstadt.webp, CPlogom.png, director.png, live-hero.mp4 ...)
docs/        ERD, requirements, backlog, test cases
tests/       pytest suite (41 tests)
```
Your old `index.html` / nation pages / `script.js` are replaced by Flask routes and Jinja templates (same design, same CSS). Missing images fall back to a colour block, so the site still works before you copy the images.

## Setup
1. Install Python 3.10+ and MySQL or MariaDB (XAMPP/Laragon is fine). Start MySQL.
2. `python -m venv .venv` then activate it, then `pip install -r requirements.txt`
3. Set the DB login (defaults: host `localhost`, user `root`, empty password, DB `celestia_passage`):
   * Windows PowerShell: `$env:CP_DB_USER="root"; $env:CP_DB_PASSWORD=""`
   * macOS/Linux: `export CP_DB_USER=root CP_DB_PASSWORD=`
4. Build the database (**drops and recreates the tables**): `flask --app app init-db`
   (use `--no-demo` to skip demo users/slots/bookings). Or import `database/schema.sql` then `seed.sql` by hand in phpMyAdmin.
5. Run: `flask --app app run` → http://127.0.0.1:5000

## Demo accounts (created by `init-db`)
| Role | Email | Password |
|---|---|---|
| Director | director@celestiapassage.test | Director123 |
| Customer | lumine@example.com | Customer123 |
| Customer | paimon@example.com | Customer123 |
| Customer | kaeya@example.com | Customer123 |

Director login page: `/director/login` (also linked in the footer). Change these passwords before any real use.

## Where each Tranche 4 task lives
| Task | Where |
|---|---|
| Customer auth & session | `auth.py`, `security.py` (`/login`, `/register`, `/logout`) |
| Filterable catalog & availability | `customer.py: catalog, package_detail` · `templates/customer/catalog.html, package.html` |
| Itemized booking & invoice | `customer.py: book/_create_booking` (transaction + slot row lock) |
| My Bookings, countdown, passengers | `customer.py: my_bookings, booking_detail, passenger_*` · `static/js/app.js` (live countdown) |
| Director login, KPIs, queue | `director.py: login, dashboard, booking_status` |
| Package & slot CRUD | `director.py: packages, package_*, slots, slot_*` |
| Passenger management | `director.py: passengers, passenger_edit, passenger_delete` |
| Security | `db.py` (prepared statements), `validators.py`, Jinja autoescape, `security.py` (CSRF, CSP, headers) |

## Business rules
* Seats left = capacity − travelers of non-cancelled bookings. Booking locks the slot row, so it cannot oversell.
* New booking = `pending`, invoice issued, payment deadline = 48 h (`CP_PAYMENT_HOURS`). Overdue pending bookings are cancelled automatically and the seats are released.
* Status flow: pending → confirmed / cancelled; confirmed → completed (on/after departure) / cancelled.
* Customers can cancel only pending bookings; they can add/edit passengers (up to the traveler count) while pending/confirmed. Directors can view/update/delete any passenger record.
* Revenue = confirmed + completed bookings. Booking totals are calculated from the itemized lines (never stored twice).

## Security summary
Prepared statements only (SQL is never concatenated; an automated AST test enforces it) · server-side validation of every field · Jinja autoescape, no `|safe`, strict CSP, no inline JS/CSS · CSRF token on all POSTs · hashed passwords, lockout, generic login errors · role guards + ownership checks (no IDOR) · open-redirect-safe `next` · security headers · generic error pages.
For production: set `CP_SECRET_KEY`, run behind HTTPS with `CP_COOKIE_SECURE=1`, use a dedicated DB user with only the needed privileges, and serve with gunicorn/waitress instead of `flask run`.

## Tests
```
export CP_DB_USER=root CP_DB_PASSWORD=...      # the account must be allowed to create databases
pytest tests -q        # uses its own database "celestia_test" (never your real one)
```

# Celestia Passage – Tranche 5 Submission (Python Flask + MySQL/MariaDB)

Customer portal + Director portal with role-based login, itemized bookings with invoices, slot inventory and passenger manifests.

This repository contains the full-stack source code, the exported SQL schema and seed scripts, and the setup steps and sample logins below.

## Repository & branches
| Branch | Purpose |
|---|---|
| `main` | Main branch of the repository |
| `gud` | Tranche 4 – the working application |
| `id_k` | Tranche 5 – built on `gud`: SQL seed script with sample accounts, updated README |

## Folder layout
```
app.py  config.py  db.py  security.py  validators.py  services.py
auth.py  customer.py  director.py  initdb.py
database/schema.sql      exported schema (tables, constraints, views)
database/seed.sql        reference data (nations, packages, itineraries, FAQs, roles, statuses, add-ons)
database/seed_demo.sql   sample accounts, slots, bookings, invoices, passengers
templates/   static/css   static/js/app.js   static/images/
docs/        ERD, requirements, backlog, test cases
tests/       pytest suite (41 tests)
```

## Local setup
1. Install Python 3.10+ and MySQL or MariaDB (XAMPP/Laragon is fine). Start MySQL.
2. Create a virtual environment and install the requirements:
   ```
   python -m venv .venv
   # Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Configure the database connection (see the table below), then build the database (see "Database setup").
4. Run the app: `flask --app app run` → http://127.0.0.1:5000

## Database configuration
The app reads its settings from environment variables. If you set none, it uses the defaults below.

| Variable | Default | Meaning |
|---|---|---|
| `CP_DB_HOST` | `localhost` | MySQL/MariaDB host |
| `CP_DB_PORT` | `3306` | MySQL/MariaDB port |
| `CP_DB_USER` | `root` | Database user |
| `CP_DB_PASSWORD` | `root` | Database password (set it to empty if your server has none, e.g. a fresh XAMPP) |
| `CP_DB_NAME` | `celestia_passage` | Database name (letters, digits, underscores only) |
| `CP_SECRET_KEY` | auto-generated in `instance/` | Session signing key (set your own in production) |
| `CP_COOKIE_SECURE` | `0` | Set to `1` when served over HTTPS |
| `CP_PAYMENT_HOURS` | `48` | Payment window for new bookings |
| `CP_TIMEZONE` | `Asia/Manila` | Time zone used by the app |

Setting them:
* Windows PowerShell: `$env:CP_DB_USER="root"; $env:CP_DB_PASSWORD="root"`
* macOS/Linux: `export CP_DB_USER=root CP_DB_PASSWORD=root`

## Database setup
Both options **drop and recreate the tables**, so any existing data in that database is lost.

**Option A – one command (recommended)**
```
flask --app app init-db
```
This runs `schema.sql` and `seed.sql`, then creates the sample accounts, slots and bookings.
Use `--no-demo` to skip the sample accounts, slots and bookings.

**Option B – import the SQL files by hand** (phpMyAdmin or the `mysql` command line), in this order:
```
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
mysql -u root -p < database/seed_demo.sql
```
In phpMyAdmin, use the Import tab and upload the same three files one after another, in that order.
These files use the database name `celestia_passage`; if you change `CP_DB_NAME`, edit the `USE` / `CREATE DATABASE` lines to match.
Import `seed_demo.sql` only once per `schema.sql` import (it holds the sample logins).
Its dates are generated at import time in Asia/Manila time (UTC+8), matching the app's default `CP_TIMEZONE`.

## Sample accounts
Created by `init-db` (Option A) or `seed_demo.sql` (Option B).

| Role | Email | Password |
|---|---|---|
| Director / Admin | director@celestiapassage.test | Director123 |
| Customer | lumine@example.com | Customer123 |
| Customer | paimon@example.com | Customer123 |
| Customer | kaeya@example.com | Customer123 |

* Customer login: `/login` (customers can also register at `/register`)
* Director login: `/director/login` (also linked in the footer)

These are test credentials only. Change them before any real use.
The sample bookings have short payment deadlines, so overdue pending ones are auto-cancelled by design; re-run the database setup to refresh them.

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

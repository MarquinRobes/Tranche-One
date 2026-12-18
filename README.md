# Celestia Passage (Tranche-One)

A full-stack travel-booking site for seven fictional nations: Mondstadt, Liyue, Inazuma, Sumeru, Fontaine, Natlan and Snezhnaya. Travelers browse journey packages, book them with a passenger manifest and send inquiries. A travel director runs the back office: bookings, packages and support tickets.

**Stack:** Python 3 and Flask (JSON API), SQLite, a vanilla HTML/CSS/JavaScript front-end, and pytest.

## Features

**Customers**

- Register and log in
- Browse the seven nation packages (price, duration, seats left, stops, itinerary)
- Book a package for a travel date, with a passenger manifest (name, age, passport number, dietary needs)
- See their own bookings and edit their passengers' details (until the booking is cancelled)
- Send general inquiries and travel-service requests (tickets)

**Travel director (admin)**

- Dashboard totals: bookings, revenue, active packages, open tickets
- Confirm or cancel bookings. Payment status follows the booking status (Pending = Unpaid, Confirmed = Paid, Cancelled = Voided), and cancelling returns the seats to the package
- Edit or remove passengers on any booking
- Create, edit, archive and delete packages
- Answer, update and delete tickets

## Quick start (local setup)

**Prerequisites:** Python 3 with `pip` (tested with Python 3.12) and Git. Nothing else: SQLite ships with Python, so there is no database server to install.

1. **Get the code and open the project folder**

   ```bash
   git clone https://github.com/MarquinRobes/Tranche-One.git
   cd Tranche-One/CelestiaPassage
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv             # use python3 if "python" is not found
   source .venv/bin/activate        # macOS / Linux
   .venv\Scripts\activate.bat       # Windows (cmd)
   .venv\Scripts\Activate.ps1       # Windows (PowerShell)
   ```

3. **Install the dependencies** (only Flask)

   ```bash
   pip install -r requirements.txt
   ```

4. **Start the app**

   ```bash
   python app.py
   ```

5. **Open <http://127.0.0.1:5000>** and log in with one of the [test credentials](#test-credentials) below. Stop the server with `Ctrl+C`.

On first start the app creates the SQLite database at `instance/celestia.db`, loads the 7 packages and the demo accounts, and generates a private session key in `instance/secret_key`. No `.env` file or other configuration is needed for local use.

## Test credentials

| Role | Email | Password |
|------|-------|----------|
| Director (admin) | `director@celestiapassage.com` | `director123` |
| Customer | `traveler@celestiapassage.com` | `traveler123` |

These demo accounts are created automatically on first start and by `database/seed.sql`. They are for local testing only: remove or change them before any real deployment. New customers can also register on the site. The director account can only be created by the seed (see [Configuration](#configuration)).

Pages: `/` (home and login), `/director.html` (director console; sends everyone else back to `/`), and one page per nation such as `/mondstadt.html`.

## Database

### Configuration

- **Engine:** SQLite 3 through Python's built-in `sqlite3` module. There is no server, username or password to configure.
- **Location:** `instance/celestia.db` by default. Change it with the `DATABASE_PATH` environment variable (the folder is created if it does not exist).
- **Not in Git:** `instance/` and `*.db` files are git-ignored, so the database file itself is never committed. It is rebuilt either by the app or from the SQL scripts below.
- **Connection settings:** on every connection the app turns on foreign-key enforcement and WAL journal mode, so you may see `celestia.db-wal` and `celestia.db-shm` files next to the database while the app runs.

### SQL scripts

The `database/` folder holds the exported SQL (SQLite dialect):

| File | What it does |
|------|--------------|
| `database/schema.sql` | Creates the 6 tables and 6 indexes. Identical to the schema the app builds in `celestia/db.py`. |
| `database/seed.sql` | **Part 1:** the 7 nation packages the site needs. **Part 2:** demo accounts, 1 sample booking with 2 passengers, and 2 sample tickets. |
| `database/schema_and_seed.sql` | Optional: the two files above joined into one script. |

Both scripts are safe to run more than once (`CREATE ... IF NOT EXISTS`, `INSERT OR IGNORE`), so anything that is already there is left alone and only missing rows are added.

### Setting up the database

**Option 1: automatic (default).** Just start the app with `python app.py`. It creates the tables, loads the 7 packages, and (while `SEED_DEMO_DATA` is `1`) the demo accounts and sample records.

**Option 2: from the SQL scripts.** Run these from the `CelestiaPassage/` folder before the first start, then start the app as usual:

```bash
mkdir instance
sqlite3 instance/celestia.db < database/schema.sql
sqlite3 instance/celestia.db < database/seed.sql
```

No `sqlite3` command-line tool, or using Windows PowerShell (which does not support `<`)? Use Python instead:

```bash
python -c "import sqlite3,pathlib as p; c=sqlite3.connect('instance/celestia.db'); [c.executescript(p.Path(f).read_text(encoding='utf-8')) for f in ('database/schema.sql','database/seed.sql')]"
```

### What is in the database

| Table | Holds |
|-------|-------|
| `users` | Accounts. `role` is `customer` or `director`; `email` is unique ignoring case; passwords are stored only as scrypt hashes. |
| `packages` | The journey catalogue, one row per nation: price in whole pesos, seats left (`slots`), `active` flag, stops and itinerary as JSON text. |
| `bookings` | One reservation per invoice. Links to `users`. Copies the package title, nation and unit price at booking time and has no foreign key to `packages`, so bookings survive if a package is deleted. `status`: Pending, Confirmed, Cancelled. `payment_status`: Unpaid, Paid, Voided. |
| `passengers` | The manifest for a booking (name, age, passport number, dietary needs). Deleted automatically with their booking. |
| `tickets` | Inquiries (`inquiry`) and travel-service requests (`services`) with a status (Open, In Progress, Resolved) and the director's reply. |
| `audit_log` | Insert-only trail of director actions, written by the backend. Starts empty. |

Relationships: `users` 1-to-many `bookings`, `bookings` 1-to-many `passengers`, `users` 1-to-many `tickets`. `bookings.package_key` points at `packages.pkg_key` by value only.

Conventions: IDs are text with a prefix (`USR-`, `BK-`, `PAX-`, `TKT-`); timestamps are ISO-8601 UTC text; money is whole Philippine pesos; yes/no flags are `0`/`1`.

### Seed data

- **7 packages** (price, length, seats left once the sample booking is counted): Mondstadt PHP 12,500 (3 days / 2 nights, 12); Liyue 15,000 (4/3, 10); Inazuma 18,000 (4/3, 8); Sumeru 14,000 (3/3, 12); Fontaine 20,000 (5/4, 6); Natlan 16,500 (4/3, 9); Snezhnaya 22,000 (5/4, 4).
- **2 accounts:** the director and the customer from the [test credentials](#test-credentials).
- **1 booking** (`BK-1001`, Mondstadt, 2 travelers, PHP 25,000, Confirmed and Paid) departing 18 days after the seed runs, with its 2 passengers.
- **2 tickets:** one open inquiry and one travel-service request that is In Progress with a director reply.

### Starting over

Stop the app, delete the database files, and start again (or reload them with the SQL scripts):

```bash
rm -f instance/celestia.db*        # macOS / Linux
del instance\celestia.db*          # Windows (cmd or PowerShell)
```

## Configuration

The app reads its settings from **environment variables**. It does not load a `.env` file by itself, so export variables in your shell (or your host's settings) if you want to change them. All of them are optional locally.

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_PATH` | `instance/celestia.db` | Where the SQLite file lives |
| `SEED_DEMO_DATA` | `1` | `1`: on first start, create the demo accounts, sample booking and tickets. `0`: do not |
| `DIRECTOR_EMAIL` | `director@celestiapassage.com` | Email of the demo director account |
| `DIRECTOR_PASSWORD` | `director123` | Password of the demo director account |
| `SECRET_KEY` | generated into `instance/secret_key` | Signs session cookies |
| `COOKIE_SECURE` | `0` | `1` marks the session cookie HTTPS-only. Use it only when serving over HTTPS |
| `HOST` | `127.0.0.1` | Address `python app.py` listens on |
| `PORT` | `5000` | Port `python app.py` listens on |
| `FLASK_DEBUG` | off | `1` turns on debug mode with auto-reload |

`.env.example` is a template for a real deployment (`SEED_DEMO_DATA=0`, `COOKIE_SECURE=1`), not for local runs. With `SEED_DEMO_DATA=0` the app creates the packages but **no accounts at all**, so the test credentials will not exist until you load Part 2 of `database/seed.sql`.

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

121 tests passed when this README was written. Each test builds its own temporary database, so they never touch `instance/celestia.db`.

## Project structure

```text
Tranche-One/
├── README.md
└── CelestiaPassage/
    ├── app.py                  # entry point: python app.py
    ├── requirements.txt        # Flask
    ├── requirements-dev.txt    # adds pytest
    ├── .env.example            # settings template for a deployment
    ├── celestia/               # backend package
    │   ├── __init__.py         # app factory (create_app)
    │   ├── config.py           # settings from environment variables
    │   ├── db.py               # SQLite connection, transactions and schema
    │   ├── repository.py       # SQL queries for users, packages, bookings, tickets
    │   ├── services.py         # business rules: bookings, seats, packages, tickets
    │   ├── validators.py       # input checks
    │   ├── serializers.py      # database rows to JSON for the front-end
    │   ├── security.py         # sessions, CSRF, role guards, login throttling, headers
    │   ├── api.py              # /api/... endpoints
    │   ├── pages.py            # serves the HTML pages
    │   ├── seed.py             # first-run seeding
    │   ├── seed_packages.json  # the 7 packages
    │   └── errors.py           # error types
    ├── database/               # exported SQL: schema.sql, seed.sql
    ├── templates/              # HTML pages (home, director, one per nation)
    ├── static/                 # css/, js/script.js, images/
    └── tests/                  # pytest suite
```

## API overview

Every `POST`, `PUT`, `PATCH` and `DELETE` request needs the `X-CSRF-Token` header. The token comes from `GET /api/bootstrap` and is renewed on login.

**Open to everyone**

- `GET /api/bootstrap`: current session, CSRF token and the data the page needs
- `GET /api/packages`: the package catalogue
- `POST /api/auth/signup`, `POST /api/auth/login`, `POST /api/auth/logout`

**Any logged-in user**

- `GET /api/bookings`: customers get their own bookings, directors get all of them (optional `status` and `q` filters)

**Customers only**

- `POST /api/bookings`: book a package with its passengers
- `PATCH /api/bookings/<id>/passengers`: update their own passengers
- `POST /api/tickets`: send an inquiry or service request

**Directors only**

- `GET /api/director/kpis`
- `POST /api/packages`, `PUT /api/packages/<key>`, `DELETE /api/packages/<key>`
- `PATCH /api/bookings/<id>/status`
- `PATCH` and `DELETE /api/bookings/<id>/passengers/<passenger_id>`
- `PATCH` and `DELETE /api/tickets/<id>`

## Security notes

- Passwords are stored only as salted scrypt hashes.
- Session cookies are `HttpOnly` and `SameSite=Lax`, last 8 hours, and the session is renewed on login.
- Roles are enforced on the server for every protected endpoint, not just in the page.
- Login attempts are throttled (5 failures per 15 minutes) and sign-ups are rate-limited. These limits are kept in memory, per process.
- Queries pass values as parameters (`?` placeholders) rather than pasting them into SQL text.
- Responses carry a Content-Security-Policy and other security headers, and request bodies are limited to 64 KB.
- The demo accounts and their passwords are public. Do not use them outside local testing.

## Troubleshooting

- **The test logins are rejected.** The database was probably created with `SEED_DEMO_DATA=0`. Delete the database files (see [Starting over](#starting-over)) and start again, or load `database/seed.sql`.
- **PowerShell says `<` is not allowed.** Use the Python loader in [Setting up the database](#setting-up-the-database).
- **PowerShell will not activate the virtual environment.** Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again.
- **Port 5000 is already in use.** Start on another port, for example `PORT=5001 python app.py` (PowerShell: `$env:PORT=5001; python app.py`).

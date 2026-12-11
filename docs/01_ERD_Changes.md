# Tranche 4 – ERD update (vs. Tranche 3)

Diagram: `ERD_Tranche4.png` (source: `erd.mmd`). Schema: `../database/schema.sql`.

| Change | Tranche 3 | Tranche 4 | Why |
|---|---|---|---|
| Role-based authentication | `customers(full_name, email)` – no login | **`roles`** + **`users`** (role_id, password_hash, failed_logins, locked_until, is_active) – replaces `customers` | Customer vs Director access; lockout; hashed passwords |
| Slot inventory | none (any date accepted) | **`package_slots`** (package_id, departure_date, capacity, is_open) UNIQUE(package, date) | Seat availability; director inventory CRUD |
| Booking | `customer_id`, `package_id`, `travel_date` | `user_id`, **`slot_id`**, `payment_deadline`, `cancel_reason`, `updated_at`; package/date now derived through the slot (3NF) | Capacity control, countdown/deadline |
| Itemized lines | total = unit_price × travelers | **`booking_items`** (description, quantity, unit_price, addon_id) + **`addons`** catalog | Itemized booking & invoice |
| Invoice | none | **`invoices`** (1:1 with booking, `invoice_number` INV-YYYY-######, issued_at, due_at) | Invoice reference |
| Passenger manifest | none | **`passengers`** (booking_id, full_name, birth_date, nationality, passport_no, dietary_notes) | Passenger records |
| Audit | none | **`audit_log`** | Director accountability |
| Derived values (not stored) | – | View `v_slot_availability` (seats_taken/seats_left), view `v_booking_totals` (SUM qty×unit_price) | Keeps the schema 3NF, no redundant totals |

Key rules enforced by the schema: `bookings.slot_id` → `package_slots` ON DELETE RESTRICT (a slot with bookings cannot be deleted);
`package_slots.package_id` ON DELETE CASCADE; `invoices.booking_id` UNIQUE; CHECK constraints on travelers (1-10), price ≥ 0, capacity 1-500.

Seat rule: seats_taken = Σ travelers of bookings on the slot whose status ≠ cancelled.
Revenue rule: Σ booking totals where status ∈ {confirmed, completed}.

## Addendum – `inquiries`
New standalone table `inquiries` (inquiry_id PK, inquiry_type ENUM general|service, service_category, service_detail, full_name, phone, email, message, status ENUM new|handled, created_at, handled_at, handled_by FK → users.user_id ON DELETE SET NULL). Anonymous visitors can submit, so there is no customer FK.

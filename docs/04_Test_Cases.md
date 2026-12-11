# Tranche 4 – Verification test cases

All cases are automated (`pytest tests`) against a real MariaDB. **Result of the last run: 50 passed, 0 failed.**

| TC | Req. | Steps | Expected result | Automated test | Result |
|---|---|---|---|---|---|
| TC-01 | FR-01 | Register with valid data, then open My Bookings | Account created, auto logged in, password stored hashed | `test_register_and_login_flow` | Pass |
| TC-02 | FR-01 | Register with short name, bad email, weak password, mismatch, duplicate email, `<script>` name | Each rejected (HTTP 400) with field message | `test_register_validation / test_register_name_rejects_markup` | Pass |
| TC-03 | FR-03 | Wrong password vs unknown email | Same generic message | `test_login_generic_error_and_lockout` | Pass |
| TC-04 | FR-03 | 5 wrong passwords then correct one | Account locked, login refused | `test_login_generic_error_and_lockout` | Pass |
| TC-05 | FR-13 | Customer creds on director login & reverse; customer opens /director; director opens /bookings | 401 / 403 | `test_roles_are_separated` | Pass |
| TC-06 | FR-01 | Logout, then open /bookings | Redirect to login; logout without CSRF = 400 | `test_logout_and_protected` | Pass |
| TC-07 | SR-07 | Login with next=https://evil.com, //evil.com, javascript: | Redirect stays on site | `test_open_redirect_blocked` | Pass |
| TC-08 | SR-04 | POST login/cancel/passenger without or with forged token | 400 | `test_csrf_required_everywhere` | Pass |
| TC-09 | FR-02 | Inspect session cookie | HttpOnly + SameSite=Lax | `test_session_cookie_flags` | Pass |
| TC-20 | FR-04 | Filter by nation / max price / search / dates / sort; wildcard `%`; invalid values | Correct counts; invalid values ignored with message, no crash | `test_catalog_filters` | Pass |
| TC-21 | FR-05 | Guest opens package page | Departures table; booking form hidden, 'Log in to book' | `test_package_page_requires_login_to_book` | Pass |
| TC-22 | FR-06/08 | Book 3 travelers + airport transfer + private guide | Items 3×12,500, 3×1,500, 1×3,500; ref CP-XXXXXX; INV-YYYY-######; deadline +48h; total ₱45,500… shown | `test_booking_creates_itemized_invoice` | Pass |
| TC-23 | FR-07 | Travelers 0/11, bad slot id, slot of another package, bad add-on, closed slot | All rejected, nothing inserted | `test_booking_validation` | Pass |
| TC-24 | FR-07 | Book 5, then 4 (only 3 left), then 3, then 1; cancel and rebook | Oversell blocked; seats freed by cancel | `test_no_overselling_and_seat_release` | Pass |
| TC-25 | FR-07 | 4 simultaneous bookings of 3 seats on a 4-seat slot | Exactly one succeeds | `test_concurrent_bookings_cannot_oversell` | Pass |
| TC-26 | SR-05 | Customer B opens/cancels/adds passenger to customer A's booking | 404, no change | `test_idor_other_customers_booking` | Pass |
| TC-27 | FR-10 | My Bookings + status filter + countdown label | Own bookings only; filter works; bad filter ignored | `test_my_bookings_filter_and_countdown` | Pass |
| TC-28 | FR-09 | Pending booking past deadline, open any page | Cancelled 'Payment deadline passed' | `test_overdue_pending_expires_and_frees_seats` | Pass |
| TC-29 | FR-11 | Add passenger, add beyond traveler count, edit, edit passenger of another booking | Saved (passport upper-cased); 'list is full'; update OK; 404 | `test_passenger_manifest_customer` | Pass |
| TC-30 | FR-11/SR-02 | Passenger with markup, empty, future/invalid birth date, digits in nationality, bad passport, 201-char note | All rejected | `test_passenger_validation` | Pass |
| TC-31 | FR-12 | Cancel pending; try to edit manifest of cancelled booking | Cancelled; manifest locked | `test_customer_cancel_rules` | Pass |
| TC-40 | FR-14 | Open dashboard | KPIs equal DB values (4 / 2 / 1 / 7 / ₱100,500 on demo data) | `test_kpis_match_database` | Pass |
| TC-41 | FR-14 | Confirm a pending booking | Pending −1, Confirmed +1, revenue increases | `test_kpis_update_live` | Pass |
| TC-42 | FR-15 | Search by name/ref/email; filter status/package; wildcard; garbage params; paging | Correct rows; no crash; Page x of y | `test_queue_search_filter_sort_paging` | Pass |
| TC-43 | FR-16 | Illegal transitions; complete before departure; valid transitions; cancel | Rejected / allowed per workflow; audit rows written | `test_status_workflow` | Pass |
| TC-44 | SR-07 | Status update with next=https://evil.com | Stays on site | `test_status_next_redirect_safe` | Pass |
| TC-45 | FR-17 | Create, read, edit, deactivate, delete a package (price '9,999.50', stops list) | All work; inactive hidden from customers | `test_package_crud` | Pass |
| TC-46 | FR-17/SR-02 | Short title, negative/non-numeric price, 0 days, nights>days, path-traversal/exe image, bad nation, long stop list | All rejected | `test_package_validation` | Pass |
| TC-47 | FR-17 | Delete a package that has bookings | Blocked with message; data intact | `test_delete_package_with_bookings_blocked` | Pass |
| TC-48 | FR-18 | Create/update/delete slot; duplicate date; past date; capacity 0 | Works / rejected correctly | `test_slot_crud` | Pass |
| TC-49 | FR-18 | Lower capacity below booked seats, move or delete a booked slot | Blocked; closing allowed | `test_slot_protection_when_booked` | Pass |
| TC-50 | FR-19 | Search passengers, filter by booking, edit (valid/invalid), delete | Works; unsafe redirect ignored | `test_passenger_management` | Pass |
| TC-60 | SR-01 | AST scan of all application Python | No dynamic SQL; helpers get literals only | `test_every_sql_statement_is_a_literal_with_placeholders` | Pass |
| TC-61 | SR-01 | Inspect db layer | Single prepared cursor factory | `test_db_layer_uses_prepared_cursor` | Pass |
| TC-62 | SR-01 | SQLi strings (`' OR '1'='1`, `'; DROP TABLE users; --`, …) in every text input/filter/login/register | Rejected or treated as data; table row counts unchanged | `test_sqli_in_every_text_input_is_harmless` | Pass |
| TC-63 | SR-01 | `' OR 1=1 --` login bypass | 401 | `test_sqli_login_bypass_fails` | Pass |
| TC-70 | SR-03 | Store `<script>` in notes, package title/description/stops; search reflection; error pages | Rendered as `&lt;script&gt;`, never executable | `test_xss_is_escaped_everywhere` | Pass |
| TC-71 | SR-03 | Scan templates/code | No `|safe`, Markup, inline script/style/handlers | `test_templates_have_no_unsafe_output_or_inline_code` | Pass |
| TC-72 | SR-09 | Response headers | CSP without unsafe-inline, XFO, nosniff, no-store | `test_security_headers` | Pass |
| TC-73 | SR-08 | 404s, path traversal on /static, huge body | 404 / 413, no stack trace | `test_unknown_routes_and_methods_dont_leak / test_large_request_rejected` | Pass |

*Manual check (browser):* theme toggle, live price estimate, live countdown and the broken-image fallback were verified with a headless Chromium run (no console/CSP errors).

## Addendum – Contact modal (General inquiry / Other travel services)

| TC | Req. | Steps | Expected result | Automated test | Result |
|---|---|---|---|---|---|
| TC-50 | FR-16 | Open any public page | Modal with 3 options, both forms present, no inline script | `test_modal_present_on_pages` | Pass |
| TC-51 | FR-16 | Submit a valid General inquiry | Saved as `new`, success message | `test_general_inquiry_saved` | Pass |
| TC-52 | FR-17 | Submit a valid Other travel services request | Category + detail + notes saved | `test_service_inquiry_saved` | Pass |
| TC-53 | SR-02 | Markup name, bad email/phone, short message, forged service or detail | Each rejected (400), nothing stored | `test_validation_rejects_bad_input` | Pass |
| TC-54 | SR-04 | Post without CSRF token | 400, nothing stored | `test_csrf_required` | Pass |
| TC-55 | SR-01 | Message containing `'; DROP TABLE users; --` | Stored as plain text, tables intact | `test_sql_injection_stored_as_text` | Pass |
| TC-56 | SR-06 | 7 submissions from one email in 10 min | 5 accepted, rest 429 | `test_flood_guard` | Pass |
| TC-57 | FR-18/SR-03 | Director opens Inquiries, filters, marks handled/reopens; message holds `<img onerror>` | Escaped output; status changes; bad filters ignored | `test_director_inquiries_and_xss_escaped` | Pass |
| TC-58 | FR-13 | Guest/customer opens /director/inquiries | Refused | `test_inquiries_director_only` | Pass |

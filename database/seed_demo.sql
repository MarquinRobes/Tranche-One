-- Celestia Passage - Tranche 5 demo data (sample accounts, slots, bookings, invoices, passengers).
--
-- SQL version of what `flask --app app init-db` creates in Python, so the database can also be
-- built by hand (phpMyAdmin / mysql CLI) and still have working logins.
--
-- Import order:  schema.sql  ->  seed.sql  ->  seed_demo.sql
-- Run it only once per fresh schema.sql import (re-running it alone fails on the unique emails).
-- Do not run it after `flask init-db`; that command already loads the same demo data.
--
-- Dates are relative to the moment of import and use Asia/Manila time (UTC+8), the app's default CP_TIMEZONE,
-- whatever time zone the DB server itself is set to. If you change CP_TIMEZONE, change the 8 in @cp_now below.
-- Demo pending bookings have short payment deadlines and are auto-cancelled by the app once overdue.
--
-- Sample logins (passwords are stored as scrypt hashes, never plain text):
--   director@celestiapassage.test   Director123   (director)
--   lumine@example.com              Customer123   (customer)
--   paimon@example.com              Customer123   (customer)
--   kaeya@example.com               Customer123   (customer)
USE celestia_passage;
SET NAMES utf8mb4;
SET @cp_now   = UTC_TIMESTAMP() + INTERVAL 8 HOUR;   -- "now" as the app sees it (Asia/Manila)
SET @cp_today = DATE(@cp_now);

-- ---------------------------------------------------------------- users
INSERT INTO users (role_id, full_name, email, phone, password_hash, created_at) VALUES
((SELECT role_id FROM roles WHERE name = 'director'), 'Celestia Director', 'director@celestiapassage.test', '+63 969 123 4567',
 'scrypt:32768:8:1$GcL8T1xyJvavA5Ss$89d70635f12807981a483a66e365c477d1a642e02cc864f7cadb45188fabe61ddb2cced2a776ba198d95d902fe86c36153bec8104d7187523e6352575aea03c5', @cp_now),
((SELECT role_id FROM roles WHERE name = 'customer'), 'Lumine Aether', 'lumine@example.com', '+63 917 000 0001',
 'scrypt:32768:8:1$HCggHJj8a0fVwZS1$6a35ee31fd907e3f640de0376e1d7e144312e7dae68268c0e59593508ead9cab5652a80d96828f016442be3a241de08e31d7d201c83246db4b21c0347004fed9', @cp_now),
((SELECT role_id FROM roles WHERE name = 'customer'), 'Paimon Guide', 'paimon@example.com', '+63 917 000 0002',
 'scrypt:32768:8:1$Ko1V2uKwLHMi07zB$377b1e6f26afdc04568f108cb6330870552b451d81f58451c94fa357d167aa1679daca5d274da460b48ed28cab28b00cb797b74af4ff9da6da4d08f76508cc9c', @cp_now),
((SELECT role_id FROM roles WHERE name = 'customer'), 'Kaeya Alberich', 'kaeya@example.com', NULL,
 'scrypt:32768:8:1$plmlIaRsf5NGmqtU$64cd58b3d65bc70c643b141a9549c0ad73e842b9bfa6efdca6d8c628c12e6548a9206e2ce7cf8cb3741a6903669a98931a25e5dcb01594de7e5602893b27ce1a', @cp_now);

-- ---------------------------------------------------------------- slot inventory
-- Three upcoming departures per package, plus one past (closed) departure for package 1.
INSERT INTO package_slots (package_id, departure_date, capacity, is_open) VALUES
(1, @cp_today + INTERVAL 31 DAY, 12, 1), (1, @cp_today + INTERVAL 61 DAY, 10, 1), (1, @cp_today + INTERVAL 96 DAY, 8, 1),
(2, @cp_today + INTERVAL 32 DAY, 12, 1), (2, @cp_today + INTERVAL 62 DAY, 10, 1), (2, @cp_today + INTERVAL 97 DAY, 8, 1),
(3, @cp_today + INTERVAL 33 DAY, 12, 1), (3, @cp_today + INTERVAL 63 DAY, 10, 1), (3, @cp_today + INTERVAL 98 DAY, 8, 1),
(4, @cp_today + INTERVAL 34 DAY, 12, 1), (4, @cp_today + INTERVAL 64 DAY, 10, 1), (4, @cp_today + INTERVAL 99 DAY, 8, 1),
(5, @cp_today + INTERVAL 35 DAY, 12, 1), (5, @cp_today + INTERVAL 65 DAY, 10, 1), (5, @cp_today + INTERVAL 100 DAY, 8, 1),
(6, @cp_today + INTERVAL 36 DAY, 12, 1), (6, @cp_today + INTERVAL 66 DAY, 10, 1), (6, @cp_today + INTERVAL 101 DAY, 8, 1),
(7, @cp_today + INTERVAL 37 DAY, 12, 1), (7, @cp_today + INTERVAL 67 DAY, 10, 1), (7, @cp_today + INTERVAL 102 DAY, 8, 1),
(1, @cp_today - INTERVAL 20 DAY, 10, 0);

-- ---------------------------------------------------------------- bookings
INSERT INTO bookings (reference, user_id, slot_id, travelers, unit_price, status_id, payment_deadline, created_at, updated_at) VALUES
('CP-A1B2C3',
 (SELECT user_id FROM users WHERE email = 'lumine@example.com'),
 (SELECT slot_id FROM package_slots WHERE package_id = 1 AND departure_date = @cp_today + INTERVAL 31 DAY),
 2, 12500, (SELECT status_id FROM booking_statuses WHERE name = 'pending'),
 @cp_now + INTERVAL 30 HOUR, @cp_now - INTERVAL 5 HOUR, @cp_now),
('CP-D4E5F6',
 (SELECT user_id FROM users WHERE email = 'paimon@example.com'),
 (SELECT slot_id FROM package_slots WHERE package_id = 3 AND departure_date = @cp_today + INTERVAL 63 DAY),
 4, 18000, (SELECT status_id FROM booking_statuses WHERE name = 'confirmed'),
 @cp_now + INTERVAL 40 HOUR, @cp_now - INTERVAL 5 HOUR, @cp_now),
('CP-G7H8J9',
 (SELECT user_id FROM users WHERE email = 'kaeya@example.com'),
 (SELECT slot_id FROM package_slots WHERE package_id = 5 AND departure_date = @cp_today + INTERVAL 35 DAY),
 2, 20000, (SELECT status_id FROM booking_statuses WHERE name = 'pending'),
 @cp_now + INTERVAL 12 HOUR, @cp_now - INTERVAL 5 HOUR, @cp_now),
('CP-K2M3N4',
 (SELECT user_id FROM users WHERE email = 'lumine@example.com'),
 (SELECT slot_id FROM package_slots WHERE package_id = 1 AND is_open = 0),
 2, 12500, (SELECT status_id FROM booking_statuses WHERE name = 'completed'),
 @cp_now - INTERVAL 400 HOUR, @cp_now - INTERVAL 5 HOUR, @cp_now);

-- ---------------------------------------------------------------- itemized lines (base fare + add-ons)
INSERT INTO booking_items (booking_id, addon_id, description, quantity, unit_price) VALUES
((SELECT booking_id FROM bookings WHERE reference = 'CP-A1B2C3'), NULL,
 'The City of Freedom Expedition - package fare', 2, 12500),
((SELECT booking_id FROM bookings WHERE reference = 'CP-A1B2C3'),
 (SELECT addon_id FROM addons WHERE name = 'Airport transfer (round trip)'),
 'Airport transfer (round trip)', 2, 1500),
((SELECT booking_id FROM bookings WHERE reference = 'CP-D4E5F6'), NULL,
 'The Realm of Eternal Thunder - package fare', 4, 18000),
((SELECT booking_id FROM bookings WHERE reference = 'CP-D4E5F6'),
 (SELECT addon_id FROM addons WHERE name = 'Private guide (full day)'),
 'Private guide (full day)', 1, 3500),
((SELECT booking_id FROM bookings WHERE reference = 'CP-G7H8J9'), NULL,
 'The Capital of Justice, Steam, and Aquanics - package fare', 2, 20000),
((SELECT booking_id FROM bookings WHERE reference = 'CP-K2M3N4'), NULL,
 'The City of Freedom Expedition - package fare', 2, 12500);

-- ---------------------------------------------------------------- invoices (one per booking)
INSERT INTO invoices (booking_id, invoice_number, issued_at, due_at)
SELECT booking_id, CONCAT('INV-', YEAR(@cp_now), '-', LPAD(booking_id, 6, '0')), created_at, payment_deadline
FROM bookings
WHERE reference IN ('CP-A1B2C3', 'CP-D4E5F6', 'CP-G7H8J9', 'CP-K2M3N4');

-- ---------------------------------------------------------------- passenger manifests
INSERT INTO passengers (booking_id, full_name, birth_date, nationality, passport_no, dietary_notes) VALUES
((SELECT booking_id FROM bookings WHERE reference = 'CP-A1B2C3'), 'Lumine Aether', '1999-03-14', 'Filipino', 'P1234567', NULL),
((SELECT booking_id FROM bookings WHERE reference = 'CP-D4E5F6'), 'Paimon Guide', '2001-07-01', 'Filipino', NULL, 'Vegetarian'),
((SELECT booking_id FROM bookings WHERE reference = 'CP-K2M3N4'), 'Lumine Aether', '1999-03-14', 'Filipino', NULL, NULL),
((SELECT booking_id FROM bookings WHERE reference = 'CP-K2M3N4'), 'Aether Traveler', '1998-11-02', 'Filipino', NULL, NULL);

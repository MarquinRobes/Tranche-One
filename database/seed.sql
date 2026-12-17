-- =============================================================================
--  Celestia Passage - seed data (SQLite 3)
-- =============================================================================
--  Run AFTER schema.sql (run from the CelestiaPassage/ folder):
--      sqlite3 instance/celestia.db < database/seed.sql
--
--  Part 1  Journey catalogue ........ the 7 nation packages the site needs
--  Part 2  Demo accounts and records  test logins, 1 booking (2 travelers), 2 tickets
--                                     (local / demo use; same data as SEED_DEMO_DATA=1)
--
--  TEST CREDENTIALS
--      Director : director@celestiapassage.com  /  director123
--      Customer : traveler@celestiapassage.com  /  traveler123
--  Passwords are stored as Werkzeug scrypt hashes, not as plain text.
--  Remove Part 2 before using this database for anything real.
--
--  Safe to re-run: every INSERT is INSERT OR IGNORE and the slot adjustment is
--  guarded, so a second run changes nothing.
-- =============================================================================

PRAGMA foreign_keys = ON;

BEGIN;

-- -----------------------------------------------------------------------------
-- Part 1 - Journey catalogue
-- -----------------------------------------------------------------------------
INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('mondstadt', 'Mondstadt', 'The Nation of Freedom', 'The City of Freedom Expedition',
   'Experience the romantic charm of windmills, rolling green hills, and historic stone architecture. Perfect for travelers looking for a relaxing nature getaway.',
   12500, '3 Days / 2 Nights', 14, 1,
   '../static/images/mondstadt.webp', '../static/images/homebg.png', NULL, '#287d73',
   '["Cider Lake", "Windrise", "Grand Cathedral of Mondstadt"]',
   '[["Arrival in the City of Freedom", "Private transfer, old-city orientation walk, Cathedral visit, and welcome dinner.", "../static/images/cath.webp"], ["Windrise", "A guided countryside escape, lakeside picnic, and golden-hour windmill views.", "../static/images/wind.png"], ["Leisurely farewell", "Local market morning and a relaxed departure transfer.", "../static/images/depart1.webp"]]',
   1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('liyue', 'Liyue', 'The Nation of Contracts', 'The Harbor of Stone and Commerce',
   'A bustling port city tour blending breathtaking mountain ranges, ancient folklore, and world-class culinary adventures.',
   15000, '4 Days / 3 Nights', 10, 1,
   '../static/images/liyue.jpg', NULL, '../static/images/director.png', '#a4681d',
   '["Liyue Harbor", "Mt. Aocang", "Wangshu Inn"]',
   '[["Harbor lights", "Arrival, waterfront promenade, and chef-led tasting dinner.", "../static/images/harbor.webp"], ["Above the clouds", "Full-day Mt. Aocang scenic excursion with a private guide.", "../static/images/mt.webp"], ["Ancient roads", "Folklore trail and sunset at Wangshu Inn.", "../static/images/wangshu.webp"], ["Market morning", "Souvenir stop and assisted departure.", "../static/images/depart2.webp"]]',
   2, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('inazuma', 'Inazuma', 'The Nation of Eternity', 'The Realm of Eternal Thunder',
   'Discover a culturally rich archipelago featuring striking purple foliage, traditional shrines, and serene coastal views.',
   18000, '4 Days / 3 Nights', 8, 1,
   '../static/images/inazuma.webp', NULL, NULL, '#7954a7',
   '["Narukami Island Grand Shrine", "Ritou Trading Port", "Tenshukaku"]',
   '[["Across the narrows", "Arrival at Ritou and a lantern-lit welcome meal.", "../static/images/ritou.webp"], ["Sacred Narukami", "Shrine trail, garden tea, and coastal viewpoints.", "../static/images/narukami.png"], ["Seat of eternity", "Tenshukaku heritage tour and artisan workshop.", "../static/images/tenshukaku.webp"], ["Island farewell", "A relaxed breakfast and port transfer.", "../static/images/depart3.webp"]]',
   3, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('sumeru', 'Sumeru', 'The Nation of Wisdom', 'The City of Wisdom & Rainforest Retreat',
   'A dual-environment journey taking you from the majestic halls of learning to the dense, mystical canopies of the rainforest.',
   14000, '3 Days / 3 Nights', 12, 1,
   '../static/images/sumeru.webp', NULL, NULL, '#397a4c',
   '["Sumeru City Academy", "Gandharva Ville", "Caravan Ribat"]',
   '[["City of scholars", "Academy district walk, bazaar lunch, and cultural briefing.", "../static/images/academy.webp"], ["Under the canopy", "Guided rainforest trek and evening in Gandharva Ville.", "../static/images/gandharva.png"], ["Desert threshold", "Caravan Ribat excursion and stargazing supper.", "../static/images/caravan.png"]]',
   4, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('fontaine', 'Fontaine', 'The Nation of Justice', 'The Capital of Justice, Steam, and Aquanics',
   'Step into a picturesque hub of art, fashion, and advanced clockwork engineering surrounded by pristine waters.',
   20000, '5 Days / 4 Nights', 6, 1,
   '../static/images/fontaine.webp', NULL, NULL, '#3975a9',
   '["Court of Fontaine", "Opera Epiclese", "Lucine Fountain"]',
   '[["A grand entrance", "Aquabus arrival and boulevard orientation.", "../static/images/aquabus.webp"], ["Court & couture", "Architecture walk and fashion atelier visit.", "../static/images/court.jpg"], ["A day at the opera", "Opera Epiclese tour and evening performance.", "../static/images/opera.png"], ["Waters of Fontaine", "Lucine Fountain, and tasting menu.", "../static/images/waters.jpg"], ["Final promenade", "Leisure time and private departure.", "../static/images/depart5.jpg"]]',
   5, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('natlan', 'Natlan', 'The Nation of War', 'The Land of Ash, Hot Springs, and Valor',
   'An energetic adventure featuring dramatic volcanic landscapes, therapeutic thermal springs, and vibrant tribal festivals.',
   16500, '4 Days / 3 Nights', 9, 1,
   '../static/images/natlan.png', NULL, NULL, '#b84c31',
   '["Tepecac Stadium", "Children of the Echoes Canyon", "People of the Springs basin"]',
   '[["Welcome to Natlan", "Arrival celebration and regional feast.", "../static/images/welcome.webp"], ["Echoes of the canyon", "Guided canyon route and craft village visit.", "../static/images/canyon.webp"], ["Fire & water", "Volcanic overlook, hot springs, and festival evening.", "../static/images/spring.jpg"], ["Champion''s farewell", "Tepecac Stadium tour and departure.", "../static/images/stadium.webp"]]',
   6, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO packages
  (pkg_key, nation, eyebrow, title, description, price, duration, slots, active,
   image, hero_image, director_image, color, stops, itinerary, sort_order, created_at)
VALUES
  ('snezhnaya', 'Snezhnaya', 'The Nation of Love', 'The Eternal White Tundra',
   'A majestic winter expedition exploring frosted architectural marvels, grand palaces, and cozy alpine chalets under the aurora.',
   22000, '5 Days / 4 Nights', 4, 1,
   '../static/images/snezhnaya.webp', NULL, NULL, '#568295',
   '["Zapolyarny Palace outskirts", "Frost-bound Valleys", "Glacial Outposts"]',
   '[["Into the north", "Heated transfer, equipment fitting, and fireside dinner.", "../static/images/arrival.webp"], ["Palace horizons", "Architecture route around the Zapolyarny outskirts.", "../static/images/palace.avif"], ["Frost-bound valleys", "Guided snow trek and alpine chalet lunch.", "../static/images/valley.webp"], ["Under the aurora", "Glacial outpost excursion and northern-lights watch.", "../static/images/aurora.webp"], ["Warm farewell", "Slow breakfast and assisted departure.", "../static/images/farewell.jpg"]]',
   7, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

-- -----------------------------------------------------------------------------
-- Part 2 - Demo accounts and sample records
-- -----------------------------------------------------------------------------

-- Accounts (emails are stored in lower case; hashes are scrypt, see header)
INSERT OR IGNORE INTO users (id, name, email, password_hash, role, created_at) VALUES
  ('USR-DIR-01',  'Travel Director', 'director@celestiapassage.com', 'scrypt:32768:8:1$shshmtvQHltLJQFF$a0c71d1e9e356f3aa5df349191efb388056314bbb12297b1c026a1c97a1333e8930b2fbc7b834edfc58ee6950a147ef391e3814bfcb035ad4f19536fd179d866', 'director', strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
  ('USR-CUST-01', 'Aether Traveler', 'traveler@celestiapassage.com', 'scrypt:32768:8:1$ZrJwwr9mF8ItLy0B$ed7be3a1bd94685e0af580d9d8eec7e2459a00fd42daf5c49103778da024b398670d4da147561f3e41216fe7c0345104120e18aa834f9820887edf8299d61e25', 'customer', strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

-- The sample booking below holds 2 travelers, so take 2 of Mondstadt's 14 slots.
-- Guarded by NOT EXISTS so re-running this file does not subtract them twice.
UPDATE packages
   SET slots = slots - 2
 WHERE pkg_key = 'mondstadt'
   AND NOT EXISTS (SELECT 1 FROM bookings WHERE id = 'BK-1001');

-- Sample booking: confirmed and paid, departing 18 days from the day the seed runs
INSERT OR IGNORE INTO bookings
  (id, invoice_ref, user_id, customer_name, customer_email, package_key, package_title, nation,
   travel_date, travelers_count, unit_price, total_amount, status, payment_status, created_at)
VALUES
  ('BK-1001', 'INV-2026-8841', 'USR-CUST-01', 'Aether Traveler', 'traveler@celestiapassage.com',
   'mondstadt', 'The City of Freedom Expedition', 'Mondstadt',
   date('now', '+18 days'), 2, 12500, 25000, 'Confirmed', 'Paid', strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO passengers (id, booking_id, full_name, age, passport_no, dietary, position) VALUES
  ('PAX-101', 'BK-1001', 'Aether Traveler', 21, 'TVT-994012', 'None', 0),
  ('PAX-102', 'BK-1001', 'Paimon Guide',    18, 'TVT-994013', 'Sweet Madame preference', 1);

-- Sample tickets: one open inquiry, one travel-service request already being handled
INSERT OR IGNORE INTO tickets
  (id, ticket_ref, kind, type_label, user_id, name, email, phone, topic, message,
   status, director_reply, created_at, updated_at)
VALUES
  ('TKT-2001', 'INQ-2026-4109', 'inquiry', 'General Inquiry', 'USR-CUST-01',
   'Aether Traveler', 'traveler@celestiapassage.com', '+63 917 555 0142',
   'Custom Itinerary & Pace',
   'Can we add an extra half-day around Windrise for photography and request vegetarian meals for two travelers?',
   'Open', '', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-2 hours'), strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-2 hours')),
  ('TKT-2002', 'SRV-2026-7320', 'services', 'Travel Service', 'USR-CUST-01',
   'Aether Traveler', 'traveler@celestiapassage.com', '+63 917 555 0142',
   'Passport Assistance — Passport Renewal',
   'Travelling to Fontaine next month; need guidance on document checklist and appointment timing.',
   'In Progress',
   'We have prepared your Fontaine entry & renewal checklist and will message you today with slot options.',
   strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-1 day'), strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-3 hours'));

COMMIT;

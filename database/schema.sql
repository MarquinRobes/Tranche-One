-- Celestia Passage - Tranche 4 schema (MySQL 8 / MariaDB 10.x, utf8mb4, 3NF)
-- Changes vs Tranche 3: customers -> users + roles (RBAC), new package_slots (inventory),
-- addons, booking_items (itemized lines), invoices, passengers (manifest), audit_log.
CREATE DATABASE IF NOT EXISTS celestia_passage CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE celestia_passage;

SET FOREIGN_KEY_CHECKS = 0;
DROP VIEW  IF EXISTS v_slot_availability;
DROP VIEW  IF EXISTS v_booking_totals;
DROP TABLE IF EXISTS inquiries, audit_log, passengers, invoices, booking_items, bookings, booking_statuses,
  addons, package_slots, users, roles, customers, faqs, site_settings, itinerary_days, package_stops, packages, nations;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE roles (
  role_id TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name    VARCHAR(20) NOT NULL UNIQUE            -- 'customer', 'director'
) ENGINE=InnoDB;

CREATE TABLE users (
  user_id       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  role_id       TINYINT UNSIGNED NOT NULL,
  full_name     VARCHAR(120) NOT NULL,
  email         VARCHAR(150) NOT NULL UNIQUE,
  phone         VARCHAR(25)  NULL,
  password_hash VARCHAR(255) NOT NULL,            -- werkzeug hash, never plain text
  failed_logins TINYINT UNSIGNED NOT NULL DEFAULT 0,
  locked_until  DATETIME NULL,
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  created_at    DATETIME NOT NULL,
  last_login_at DATETIME NULL,
  CONSTRAINT fk_user_role FOREIGN KEY (role_id) REFERENCES roles(role_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE nations (
  nation_id    INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  slug         VARCHAR(40) NOT NULL UNIQUE,
  name         VARCHAR(60) NOT NULL,
  eyebrow      VARCHAR(80) NOT NULL,
  accent_color CHAR(7)     NOT NULL
) ENGINE=InnoDB;

CREATE TABLE packages (
  package_id       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nation_id        INT UNSIGNED NOT NULL,
  title            VARCHAR(150) NOT NULL,
  description      TEXT NOT NULL,
  price_per_person DECIMAL(10,2) NOT NULL CHECK (price_per_person >= 0),
  days             TINYINT UNSIGNED NOT NULL CHECK (days BETWEEN 1 AND 30),
  nights           TINYINT UNSIGNED NOT NULL CHECK (nights BETWEEN 0 AND 30),
  image_file       VARCHAR(120) NOT NULL,
  is_active        TINYINT(1) NOT NULL DEFAULT 1,
  CONSTRAINT fk_package_nation FOREIGN KEY (nation_id) REFERENCES nations(nation_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE package_stops (
  stop_id    INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  package_id INT UNSIGNED NOT NULL,
  stop_order TINYINT UNSIGNED NOT NULL,
  name       VARCHAR(120) NOT NULL,
  UNIQUE KEY uq_stop_order (package_id, stop_order),
  CONSTRAINT fk_stop_package FOREIGN KEY (package_id) REFERENCES packages(package_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE itinerary_days (
  day_id      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  package_id  INT UNSIGNED NOT NULL,
  day_number  TINYINT UNSIGNED NOT NULL,
  title       VARCHAR(120) NOT NULL,
  description TEXT NOT NULL,
  image_file  VARCHAR(120) NOT NULL,
  UNIQUE KEY uq_day (package_id, day_number),
  CONSTRAINT fk_day_package FOREIGN KEY (package_id) REFERENCES packages(package_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- Slot inventory: one row per departure date of a package. Seats left is DERIVED (see view).
CREATE TABLE package_slots (
  slot_id        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  package_id     INT UNSIGNED NOT NULL,
  departure_date DATE NOT NULL,
  capacity       SMALLINT UNSIGNED NOT NULL CHECK (capacity BETWEEN 1 AND 500),
  is_open        TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE KEY uq_slot (package_id, departure_date),
  CONSTRAINT fk_slot_package FOREIGN KEY (package_id) REFERENCES packages(package_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE addons (
  addon_id     INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name         VARCHAR(100) NOT NULL UNIQUE,
  description  VARCHAR(255) NOT NULL,
  price        DECIMAL(10,2) NOT NULL CHECK (price >= 0),
  pricing_type ENUM('per_person','per_booking') NOT NULL,
  is_active    TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

CREATE TABLE faqs (
  faq_id     INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  question   VARCHAR(200) NOT NULL,
  answer     TEXT NOT NULL,
  sort_order TINYINT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE site_settings (
  setting_key   VARCHAR(60) PRIMARY KEY,
  setting_value VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE booking_statuses (
  status_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name      VARCHAR(30) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE bookings (
  booking_id       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  reference        VARCHAR(12) NOT NULL UNIQUE,         -- CP-XXXXXX
  user_id          INT UNSIGNED NOT NULL,
  slot_id          INT UNSIGNED NOT NULL,
  travelers        TINYINT UNSIGNED NOT NULL CHECK (travelers BETWEEN 1 AND 10),
  unit_price       DECIMAL(10,2) NOT NULL,              -- price snapshot at booking time
  status_id        INT UNSIGNED NOT NULL,
  payment_deadline DATETIME NOT NULL,
  cancel_reason    VARCHAR(100) NULL,
  created_at       DATETIME NOT NULL,
  updated_at       DATETIME NOT NULL,
  KEY idx_booking_user (user_id),
  KEY idx_booking_slot (slot_id),
  KEY idx_booking_status (status_id, payment_deadline),
  CONSTRAINT fk_booking_user   FOREIGN KEY (user_id)   REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_booking_slot   FOREIGN KEY (slot_id)   REFERENCES package_slots(slot_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_booking_status FOREIGN KEY (status_id) REFERENCES booking_statuses(status_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- Itemized lines. Total = SUM(quantity * unit_price) (not stored -> no redundancy).
CREATE TABLE booking_items (
  item_id     INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  booking_id  INT UNSIGNED NOT NULL,
  addon_id    INT UNSIGNED NULL,                        -- NULL = the base package fare line
  description VARCHAR(150) NOT NULL,
  quantity    SMALLINT UNSIGNED NOT NULL CHECK (quantity >= 1),
  unit_price  DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),
  KEY idx_item_booking (booking_id),
  CONSTRAINT fk_item_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_item_addon FOREIGN KEY (addon_id) REFERENCES addons(addon_id)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE invoices (
  invoice_id     INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  booking_id     INT UNSIGNED NOT NULL UNIQUE,          -- exactly one invoice per booking
  invoice_number VARCHAR(20) NOT NULL UNIQUE,           -- INV-YYYY-######
  issued_at      DATETIME NOT NULL,
  due_at         DATETIME NOT NULL,
  CONSTRAINT fk_invoice_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE passengers (
  passenger_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  booking_id   INT UNSIGNED NOT NULL,
  full_name    VARCHAR(120) NOT NULL,
  birth_date   DATE NOT NULL,
  nationality  VARCHAR(60) NOT NULL,
  passport_no  VARCHAR(12) NULL,
  dietary_notes VARCHAR(200) NULL,
  KEY idx_passenger_booking (booking_id),
  CONSTRAINT fk_passenger_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE audit_log (
  audit_id   INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id    INT UNSIGNED NULL,
  action     VARCHAR(40) NOT NULL,
  entity     VARCHAR(30) NOT NULL,
  entity_id  INT UNSIGNED NULL,
  detail     VARCHAR(255) NULL,
  created_at DATETIME NOT NULL,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- Tranche 4 addition: public contact modal (General inquiry / Other travel services).
CREATE TABLE inquiries (
  inquiry_id       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  inquiry_type     ENUM('general','service') NOT NULL,
  service_category VARCHAR(20)  NULL,
  service_detail   VARCHAR(80)  NULL,
  full_name        VARCHAR(120) NOT NULL,
  phone            VARCHAR(30)  NOT NULL,
  email            VARCHAR(150) NOT NULL,
  message          VARCHAR(1000) NULL,
  status           ENUM('new','handled') NOT NULL DEFAULT 'new',
  created_at       DATETIME NOT NULL,
  handled_at       DATETIME NULL,
  handled_by       INT UNSIGNED NULL,
  KEY idx_inquiry_status (status, created_at),
  KEY idx_inquiry_email (email, created_at),
  CONSTRAINT fk_inquiry_handler FOREIGN KEY (handled_by) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;

-- Seats taken = travelers of every non-cancelled booking on the slot.
CREATE VIEW v_slot_availability AS
SELECT s.slot_id, s.package_id, s.departure_date, s.capacity, s.is_open,
       CAST(COALESCE(SUM(CASE WHEN st.name <> 'cancelled' THEN b.travelers END), 0) AS SIGNED) AS seats_taken,
       CAST(s.capacity AS SIGNED) - CAST(COALESCE(SUM(CASE WHEN st.name <> 'cancelled' THEN b.travelers END), 0) AS SIGNED) AS seats_left
FROM package_slots s
LEFT JOIN bookings b ON b.slot_id = s.slot_id
LEFT JOIN booking_statuses st ON st.status_id = b.status_id
GROUP BY s.slot_id, s.package_id, s.departure_date, s.capacity, s.is_open;

CREATE VIEW v_booking_totals AS
SELECT b.booking_id, COALESCE(SUM(i.quantity * i.unit_price), 0) AS total_amount
FROM bookings b LEFT JOIN booking_items i ON i.booking_id = b.booking_id
GROUP BY b.booking_id;

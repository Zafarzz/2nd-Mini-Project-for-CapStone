-- ============================================================================
-- Flexora — PC Club Booking & Management System
-- Relational Database Schema (MySQL 8.0)
-- Adapted from the Flexora PostgreSQL production schema (schema.dbml)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS flexora_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE flexora_db;

-- Disable FK checks temporarily for clean re-initialization
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS pcs;
DROP TABLE IF EXISTS zones;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS clubs;
SET FOREIGN_KEY_CHECKS = 1;

-- ----------------------------------------------------------------------------
-- 1. CLUBS: Gaming venues with location, operating hours, and contact details
-- ----------------------------------------------------------------------------
CREATE TABLE clubs (
    club_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(120) NOT NULL,
    city        VARCHAR(80)  NOT NULL,
    address     VARCHAR(255) NOT NULL,
    phone       VARCHAR(32)  NOT NULL,
    opens_at    TIME         NOT NULL DEFAULT '09:00:00',
    closes_at   TIME         NOT NULL DEFAULT '23:00:00',
    is_active   TINYINT(1)   NOT NULL DEFAULT 1,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_clubs_name_city (name, city),
    INDEX idx_clubs_city (city)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. ZONES: Gaming halls inside a club (Standard, VIP, Bootcamp) with base tariff
-- ----------------------------------------------------------------------------
CREATE TABLE zones (
    zone_id        INT AUTO_INCREMENT PRIMARY KEY,
    club_id        INT           NOT NULL,
    name           VARCHAR(80)   NOT NULL,
    zone_type      ENUM('Standard', 'VIP', 'Bootcamp') NOT NULL DEFAULT 'Standard',
    price_per_hour DECIMAL(10,2) NOT NULL,
    gpu            VARCHAR(80)   NOT NULL,
    cpu            VARCHAR(80)   NOT NULL,
    ram_gb         INT           NOT NULL,
    monitor_hz     INT           NOT NULL,
    created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_zones_club
        FOREIGN KEY (club_id) REFERENCES clubs(club_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_zones_price CHECK (price_per_hour > 0),
    CONSTRAINT chk_zones_ram   CHECK (ram_gb >= 8),
    UNIQUE KEY uq_zones_club_name (club_id, name),
    INDEX idx_zones_club (club_id)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. PCS (SEATS): Individual gaming workstations mapped to a club and zone
-- ----------------------------------------------------------------------------
CREATE TABLE pcs (
    pc_id       INT AUTO_INCREMENT PRIMARY KEY,
    club_id     INT           NOT NULL,
    zone_id     INT           NOT NULL,
    seat_number VARCHAR(20)   NOT NULL,
    specs       VARCHAR(200)  NOT NULL,
    hourly_rate DECIMAL(10,2) NOT NULL,
    status      ENUM('Available', 'Occupied', 'Maintenance') NOT NULL DEFAULT 'Available',
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pcs_club
        FOREIGN KEY (club_id) REFERENCES clubs(club_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_pcs_zone
        FOREIGN KEY (zone_id) REFERENCES zones(zone_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_pcs_rate CHECK (hourly_rate > 0),
    UNIQUE KEY uq_pcs_club_seat (club_id, seat_number),
    INDEX idx_pcs_club_status (club_id, status),
    INDEX idx_pcs_zone (zone_id)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. CUSTOMERS: Registered players who book PC seats across Flexora clubs
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id     INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    phone           VARCHAR(32)  NOT NULL,
    email           VARCHAR(120) DEFAULT NULL,
    membership_tier ENUM('Regular', 'Silver', 'Gold', 'VIP') NOT NULL DEFAULT 'Regular',
    is_active       TINYINT(1)   NOT NULL DEFAULT 1,
    created_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_customers_phone (phone),
    UNIQUE KEY uq_customers_email (email),
    INDEX idx_customers_tier (membership_tier)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 5. BOOKINGS: Seat reservations with time window, rate snapshot, and status
-- ----------------------------------------------------------------------------
CREATE TABLE bookings (
    booking_id           INT AUTO_INCREMENT PRIMARY KEY,
    booking_code         VARCHAR(16)   NOT NULL,
    customer_id          INT           NOT NULL,
    club_id              INT           NOT NULL,
    pc_id                INT           NOT NULL,
    start_time           DATETIME      NOT NULL,
    end_time             DATETIME      NOT NULL,
    duration_hours       DECIMAL(5,2)  NOT NULL,
    hourly_rate_snapshot DECIMAL(10,2) NOT NULL,
    total_price          DECIMAL(10,2) NOT NULL,
    status               ENUM('Active', 'Completed', 'Cancelled') NOT NULL DEFAULT 'Active',
    notes                VARCHAR(255)  DEFAULT NULL,
    created_at           TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_bookings_club
        FOREIGN KEY (club_id) REFERENCES clubs(club_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_bookings_pc
        FOREIGN KEY (pc_id) REFERENCES pcs(pc_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_bookings_time     CHECK (end_time > start_time),
    CONSTRAINT chk_bookings_duration CHECK (duration_hours > 0),
    CONSTRAINT chk_bookings_total    CHECK (total_price >= 0),
    UNIQUE KEY uq_bookings_code (booking_code),
    INDEX idx_bookings_status (status),
    INDEX idx_bookings_pc_time (pc_id, start_time, end_time),
    INDEX idx_bookings_customer (customer_id)
) ENGINE=InnoDB;

-- ============================================================
-- Railway Management System — Database Schema
-- ============================================================
-- Run this file to create the database and all tables manually:
--   mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS railway_management;
USE railway_management;

-- ── Users Table ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password      VARCHAR(255) NOT NULL COMMENT 'SHA-256 hash',
    full_name     VARCHAR(100) NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    phone         VARCHAR(15)  NOT NULL,
    role          ENUM('admin', 'passenger') NOT NULL DEFAULT 'passenger',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ── Trains Table ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS trains (
    train_id        INT AUTO_INCREMENT PRIMARY KEY,
    train_number    VARCHAR(10)   NOT NULL UNIQUE,
    train_name      VARCHAR(100)  NOT NULL,
    source          VARCHAR(100)  NOT NULL,
    destination     VARCHAR(100)  NOT NULL,
    departure_time  TIME          NOT NULL,
    arrival_time    TIME          NOT NULL,
    total_seats     INT           NOT NULL,
    available_seats INT           NOT NULL,
    fare            DECIMAL(10,2) NOT NULL,
    train_status    ENUM('active', 'cancelled') NOT NULL DEFAULT 'active',
    INDEX idx_source_dest (source, destination)
) ENGINE=InnoDB;

-- ── Bookings Table ───────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bookings (
    booking_id    INT AUTO_INCREMENT PRIMARY KEY,
    pnr_number    VARCHAR(15)   NOT NULL UNIQUE,
    user_id       INT           NOT NULL,
    train_id      INT           NOT NULL,
    num_seats     INT           NOT NULL DEFAULT 1,
    booking_date  DATE          NOT NULL,
    travel_date   DATE          NOT NULL,
    status        ENUM('confirmed', 'cancelled') NOT NULL DEFAULT 'confirmed',
    total_fare    DECIMAL(10,2) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Foreign key constraints
    CONSTRAINT fk_booking_user  FOREIGN KEY (user_id)
        REFERENCES users(user_id)  ON DELETE CASCADE,
    CONSTRAINT fk_booking_train FOREIGN KEY (train_id)
        REFERENCES trains(train_id) ON DELETE CASCADE,

    INDEX idx_user (user_id),
    INDEX idx_pnr  (pnr_number)
) ENGINE=InnoDB;

-- ── Default Admin Account ────────────────────────────────────
-- Password: admin123  (SHA-256 hash below)

INSERT IGNORE INTO users (username, password, full_name, email, phone, role)
VALUES (
    'admin',
    '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9',
    'System Administrator',
    'admin@railway.com',
    '0000000000',
    'admin'
);

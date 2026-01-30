-- Car Rental System Database Initialization Script
-- SQLite Database Schema
--
-- ============================================
-- SECURITY WARNING - FOR DEVELOPMENT ONLY
-- ============================================
-- This script contains hardcoded demo passwords for testing purposes.
-- DO NOT use these credentials in production environments!
-- All demo accounts use the same password hash (admin123).
-- In production:
--   1. Remove all sample user data
--   2. Use secure password hashing (bcrypt/argon2)
--   3. Generate unique, strong passwords for admin accounts
-- ============================================

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS cars;
DROP TABLE IF EXISTS users;

-- ============================================
-- Table: users
-- Description: Stores both Customer and Admin users
-- ============================================
CREATE TABLE users (
    user_id VARCHAR(50) PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    role VARCHAR(20) NOT NULL CHECK(role IN ('Customer', 'Admin')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
);

-- ============================================
-- Table: cars
-- Description: Stores car inventory information
-- ============================================
CREATE TABLE cars (
    car_id VARCHAR(50) PRIMARY KEY,
    make VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year INTEGER NOT NULL,
    mileage REAL NOT NULL,
    is_available BOOLEAN DEFAULT 1,
    min_rent_period INTEGER NOT NULL,
    max_rent_period INTEGER NOT NULL,
    daily_rate REAL NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Table: bookings
-- Description: Stores rental booking information
-- ============================================
CREATE TABLE bookings (
    booking_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    car_id VARCHAR(50) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_fee REAL NOT NULL,
    status VARCHAR(20) NOT NULL CHECK(status IN ('Pending', 'Approved', 'Rejected', 'Cancelled')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    approved_by VARCHAR(50),
    FOREIGN KEY (customer_id) REFERENCES users(user_id),
    FOREIGN KEY (car_id) REFERENCES cars(car_id),
    FOREIGN KEY (approved_by) REFERENCES users(user_id)
);

-- ============================================
-- Create Indexes for better query performance
-- ============================================
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_cars_available ON cars(is_available);
CREATE INDEX idx_bookings_customer ON bookings(customer_id);
CREATE INDEX idx_bookings_car ON bookings(car_id);
CREATE INDEX idx_bookings_status ON bookings(status);

-- ============================================
-- Insert Sample Data for Testing
-- ============================================

-- WARNING: Demo accounts below use hardcoded passwords - DO NOT use in production!
-- All accounts use password: admin123 (SHA-256 hash shown below)
-- This is insecure - production should use bcrypt/argon2 with unique passwords

-- Sample Admin User (password: admin123)
INSERT INTO users (user_id, username, password_hash, email, role, is_active)
VALUES ('admin001', 'admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin@carrental.com', 'Admin', 1);

-- Sample Customer Users (all use password: admin123 - FOR DEMO ONLY)
INSERT INTO users (user_id, username, password_hash, email, role, is_active)
VALUES
    ('cust001', 'tomie1', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'tomie1@example.com', 'Customer', 1),
    ('cust002', 'tomie2', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'tomie2@example.com', 'Customer', 1),
    ('cust003', 'tomie3', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'tomie3@example.com', 'Customer', 1);

-- Sample Cars
INSERT INTO cars (car_id, make, model, year, mileage, is_available, min_rent_period, max_rent_period, daily_rate)
VALUES 
    ('car001', 'Toyota', 'Camry', 2022, 15000.5, 1, 1, 30, 65.00),
    ('car002', 'Honda', 'Civic', 2023, 8000.0, 1, 1, 30, 60.00),
    ('car003', 'Ford', 'Mustang', 2021, 20000.0, 1, 2, 14, 120.00),
    ('car004', 'Tesla', 'Model 3', 2023, 5000.0, 1, 1, 30, 150.00),
    ('car005', 'BMW', 'X5', 2022, 12000.0, 0, 3, 30, 180.00);

-- Sample Bookings
INSERT INTO bookings (booking_id, customer_id, car_id, start_date, end_date, total_fee, status, approved_by)
VALUES 
    ('book001', 'cust001', 'car001', '2025-01-15', '2025-01-20', 325.00, 'Approved', 'admin001'),
    ('book002', 'cust002', 'car002', '2025-01-18', '2025-01-25', 420.00, 'Pending', NULL),
    ('book003', 'cust003', 'car003', '2025-01-20', '2025-01-23', 360.00, 'Rejected', 'admin001');

-- ============================================
-- Display success message
-- ============================================
SELECT 'Database initialized successfully!' AS message;
SELECT 'Total Users: ' || COUNT(*) AS info FROM users;
SELECT 'Total Cars: ' || COUNT(*) AS info FROM cars;
SELECT 'Total Bookings: ' || COUNT(*) AS info FROM bookings;

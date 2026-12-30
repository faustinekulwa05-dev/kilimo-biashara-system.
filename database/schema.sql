-- ============================================
-- KILIMO BIASHARA SYSTEM - DATABASE SCHEMA
-- ============================================
-- Maelekezo: 
-- 1. Nenda http://localhost/phpmyadmin
-- 2. Bonyeza "Import" (juu)
-- 3. Chagua faili hili (schema.sql)
-- 4. Bonyeza "Go"
-- ============================================

-- Tengeneza Database
CREATE DATABASE IF NOT EXISTS kilimo_biashara_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_general_ci;

USE kilimo_biashara_db;

-- ============================================
-- JEDWALI LA WATUMIAJI (users)
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    nida_number VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    role ENUM('farmer', 'extension_officer', 'buyer', 'bank', 'admin') NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    location_ward VARCHAR(100),
    location_district VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
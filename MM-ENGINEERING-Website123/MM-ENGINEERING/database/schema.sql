-- M&M Engineering LLC — MySQL 8.0+ Database Schema
-- Charset: utf8mb4 for full English & Arabic (RTL) support

CREATE DATABASE IF NOT EXISTS mm_engineering
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE mm_engineering;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'admin',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS enquiries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    mobile VARCHAR(40) NOT NULL,
    email VARCHAR(150) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    details TEXT NOT NULL,
    service_category VARCHAR(100) NULL,
    status ENUM('new', 'in_progress', 'resolved', 'archived') NOT NULL DEFAULT 'new',
    email_sent BOOLEAN NOT NULL DEFAULT FALSE,
    email_error VARCHAR(255) NULL,
    ip_address VARCHAR(45) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_enquiries_status (status),
    INDEX idx_enquiries_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS vacancies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title_en VARCHAR(160) NOT NULL,
    title_ar VARCHAR(160) NOT NULL,
    department_en VARCHAR(120) NOT NULL,
    department_ar VARCHAR(120) NOT NULL,
    location_en VARCHAR(120) NOT NULL DEFAULT 'Port of Fujairah, UAE',
    location_ar VARCHAR(120) NOT NULL DEFAULT 'ميناء الفجيرة، الإمارات العربية المتحدة',
    employment_type VARCHAR(60) NOT NULL DEFAULT 'Full-Time',
    description_en TEXT NOT NULL,
    description_ar TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS career_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vacancy_id INT NULL,
    full_name VARCHAR(120) NOT NULL,
    mobile VARCHAR(40) NOT NULL,
    email VARCHAR(150) NOT NULL,
    position_applied VARCHAR(160) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    details TEXT NOT NULL,
    resume_filename VARCHAR(255) NOT NULL,
    resume_original_name VARCHAR(255) NOT NULL,
    status ENUM('received', 'shortlisted', 'interviewed', 'rejected') NOT NULL DEFAULT 'received',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_career_vacancy FOREIGN KEY (vacancy_id) REFERENCES vacancies(id) ON DELETE SET NULL,
    INDEX idx_career_status (status),
    INDEX idx_career_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title_en VARCHAR(180) NOT NULL,
    title_ar VARCHAR(180) NOT NULL,
    category VARCHAR(80) NOT NULL,
    client_name VARCHAR(150) NULL,
    location_en VARCHAR(140) NOT NULL DEFAULT 'Port of Fujairah, UAE',
    location_ar VARCHAR(140) NOT NULL DEFAULT 'ميناء الفجيرة، الإمارات العربية المتحدة',
    summary_en TEXT NOT NULL,
    summary_ar TEXT NOT NULL,
    image_path VARCHAR(255) NULL,
    completion_year VARCHAR(10) NULL,
    is_published BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hero_slides (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sort_order INT NOT NULL DEFAULT 1,
    title_en VARCHAR(180) NOT NULL,
    title_ar VARCHAR(180) NOT NULL,
    subtitle_en TEXT NOT NULL,
    subtitle_ar TEXT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS service_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_slug VARCHAR(80) NOT NULL UNIQUE,
    title_en VARCHAR(140) NOT NULL,
    title_ar VARCHAR(140) NOT NULL,
    summary_en TEXT NOT NULL,
    summary_ar TEXT NOT NULL,
    details_json_en TEXT NOT NULL,
    details_json_ar TEXT NOT NULL,
    icon_name VARCHAR(60) NOT NULL DEFAULT 'cog',
    sort_order INT NOT NULL DEFAULT 1,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS client_logos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    logo_path VARCHAR(255) NOT NULL,
    sort_order INT NOT NULL DEFAULT 1,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS site_translations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    key_name VARCHAR(120) NOT NULL UNIQUE,
    text_en TEXT NOT NULL,
    text_ar TEXT NOT NULL,
    section VARCHAR(60) NOT NULL DEFAULT 'general',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Game Analytics: Unlocking Tennis Data with SportRadar API
-- MySQL 8+ normalized schema.

CREATE DATABASE IF NOT EXISTS `{DB_NAME}`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `{DB_NAME}`;

CREATE TABLE IF NOT EXISTS categories (
  category_id VARCHAR(50) PRIMARY KEY,
  category_name VARCHAR(100) NOT NULL,
  CONSTRAINT uq_categories_category_name UNIQUE (category_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS competitions (
  competition_id VARCHAR(50) PRIMARY KEY,
  competition_name VARCHAR(150) NOT NULL,
  category_id VARCHAR(50) NOT NULL,
  type VARCHAR(40) NULL,
  gender VARCHAR(20) NULL,
  parent_id VARCHAR(50) NULL,
  CONSTRAINT fk_competitions_category
    FOREIGN KEY (category_id)
    REFERENCES categories (category_id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_competitions_parent
    FOREIGN KEY (parent_id)
    REFERENCES competitions (competition_id)
    ON UPDATE CASCADE
    ON DELETE SET NULL,
  INDEX idx_competitions_category_id (category_id),
  INDEX idx_competitions_type (type),
  INDEX idx_competitions_gender (gender),
  INDEX idx_competitions_parent_id (parent_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS complexes (
  complex_id VARCHAR(50) PRIMARY KEY,
  complex_name VARCHAR(150) NOT NULL,
  INDEX idx_complexes_complex_name (complex_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS venues (
  venue_id VARCHAR(50) PRIMARY KEY,
  venue_name VARCHAR(150) NOT NULL,
  city_name VARCHAR(100) NOT NULL,
  country_name VARCHAR(100) NOT NULL,
  timezone VARCHAR(100) NOT NULL,
  complex_id VARCHAR(50) NOT NULL,
  CONSTRAINT fk_venues_complex
    FOREIGN KEY (complex_id)
    REFERENCES complexes (complex_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  INDEX idx_venues_complex_id (complex_id),
  INDEX idx_venues_country_name (country_name),
  INDEX idx_venues_timezone (timezone)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS competitors (
  competitor_id VARCHAR(50) PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  country VARCHAR(100) NOT NULL,
  country_code CHAR(3) NOT NULL,
  INDEX idx_competitors_country (country),
  INDEX idx_competitors_country_code (country_code),
  INDEX idx_competitors_name (name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS competitor_rankings (
  rank_id INT AUTO_INCREMENT PRIMARY KEY,
  competitor_id VARCHAR(50) NOT NULL,
  `rank` INT NOT NULL,
  movement INT NOT NULL DEFAULT 0,
  points INT NOT NULL DEFAULT 0,
  CONSTRAINT uq_competitor_rankings_competitor UNIQUE (competitor_id),
  CONSTRAINT fk_competitor_rankings_competitor
    FOREIGN KEY (competitor_id)
    REFERENCES competitors (competitor_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT chk_competitor_rankings_rank CHECK (`rank` >= 0),
  CONSTRAINT chk_competitor_rankings_points CHECK (points >= 0),
  INDEX idx_rankings_rank (`rank`),
  INDEX idx_rankings_points (points),
  INDEX idx_rankings_movement (movement)
) ENGINE=InnoDB;

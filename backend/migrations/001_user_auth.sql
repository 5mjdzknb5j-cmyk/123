-- Migration: user-auth-system
-- Add OAuth / auth fields to users table + create sms_codes + sms_config

ALTER TABLE users
    ADD COLUMN google_sub VARCHAR(255) UNIQUE NULL AFTER internal_note,
    ADD COLUMN apple_sub  VARCHAR(255) UNIQUE NULL AFTER google_sub,
    ADD COLUMN email      VARCHAR(255)        NULL AFTER apple_sub,
    ADD COLUMN avatar_url VARCHAR(500)        NULL AFTER email,
    ADD COLUMN last_login DATETIME            NULL AFTER avatar_url;

CREATE TABLE IF NOT EXISTS sms_codes (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    phone      VARCHAR(30)  NOT NULL,
    code       VARCHAR(6)   NOT NULL,
    expires_at DATETIME     NOT NULL,
    used       TINYINT(1)   DEFAULT 0,
    created_at DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sms_codes_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS sms_config (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    provider    VARCHAR(30)  NOT NULL UNIQUE,
    credentials TEXT         NULL,
    sign_name   VARCHAR(100) NULL,
    template_id VARCHAR(100) NULL,
    is_active   TINYINT(1)   DEFAULT 0,
    updated_at  DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by  VARCHAR(50)  NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

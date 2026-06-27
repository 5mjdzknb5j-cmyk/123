-- Migration: email verification codes table

CREATE TABLE IF NOT EXISTS email_codes (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    email      VARCHAR(255) NOT NULL,
    code       VARCHAR(6)   NOT NULL,
    expires_at DATETIME     NOT NULL,
    used       TINYINT(1)   DEFAULT 0,
    created_at DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email_codes_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

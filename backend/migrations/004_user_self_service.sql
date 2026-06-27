CREATE TABLE IF NOT EXISTS user_addresses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    label VARCHAR(50) DEFAULT '',
    suburb VARCHAR(100) NOT NULL,
    address VARCHAR(500) NOT NULL,
    is_default TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_addresses_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE orders ADD COLUMN pause_from VARCHAR(10) DEFAULT NULL AFTER stripe_payment_intent;
ALTER TABLE orders ADD COLUMN pause_to VARCHAR(10) DEFAULT NULL AFTER pause_from;

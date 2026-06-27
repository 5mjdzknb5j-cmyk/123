-- 订单生效后的每日配送计划、修改日志和可撤回批量操作

CREATE TABLE IF NOT EXISTS delivery_days (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    order_no VARCHAR(50) NOT NULL,
    delivery_date VARCHAR(10) NOT NULL,
    week_start VARCHAR(10) NOT NULL,
    day_index INT NOT NULL,
    menu_id INT DEFAULT NULL,
    status VARCHAR(30) DEFAULT 'scheduled',
    completed_at DATETIME DEFAULT NULL,
    pause_reason TEXT DEFAULT NULL,
    exception_reason TEXT DEFAULT NULL,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(30) NOT NULL,
    suburb VARCHAR(100) NOT NULL,
    address VARCHAR(500) NOT NULL,
    unit_number VARCHAR(100) DEFAULT NULL,
    street_address VARCHAR(500) DEFAULT NULL,
    postcode VARCHAR(20) DEFAULT NULL,
    state VARCHAR(50) DEFAULT NULL,
    country VARCHAR(100) DEFAULT NULL,
    delivery_note TEXT DEFAULT NULL,
    placement_image TEXT DEFAULT NULL,
    drink_choice VARCHAR(30) DEFAULT 'water',
    route_group VARCHAR(10) DEFAULT NULL,
    stop_order INT DEFAULT NULL,
    assigned_driver_id INT DEFAULT NULL,
    batch_id VARCHAR(64) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_delivery_day_order_date (order_id, delivery_date),
    INDEX idx_delivery_days_date_status (delivery_date, status),
    INDEX idx_delivery_days_order (order_id),
    INDEX idx_delivery_days_route (delivery_date, route_group, stop_order),
    CONSTRAINT fk_delivery_days_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS order_change_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT DEFAULT NULL,
    order_no VARCHAR(50) DEFAULT NULL,
    delivery_day_id INT DEFAULT NULL,
    action VARCHAR(50) NOT NULL,
    actor_type VARCHAR(30) DEFAULT 'system',
    actor VARCHAR(100) DEFAULT NULL,
    before_json TEXT DEFAULT NULL,
    after_json TEXT DEFAULT NULL,
    batch_id VARCHAR(64) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_order_change_logs_order (order_id),
    INDEX idx_order_change_logs_batch (batch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS batch_operations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_id VARCHAR(64) NOT NULL UNIQUE,
    action VARCHAR(50) NOT NULL,
    description VARCHAR(255) DEFAULT NULL,
    status VARCHAR(30) DEFAULT 'applied',
    before_json TEXT DEFAULT NULL,
    after_json TEXT DEFAULT NULL,
    actor VARCHAR(100) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    reverted_at DATETIME DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS unit_number VARCHAR(100) DEFAULT NULL AFTER address;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS street_address VARCHAR(500) DEFAULT NULL AFTER unit_number;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS postcode VARCHAR(20) DEFAULT NULL AFTER street_address;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS state VARCHAR(50) DEFAULT NULL AFTER postcode;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT NULL AFTER state;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS delivery_note TEXT DEFAULT NULL AFTER country;
ALTER TABLE user_addresses ADD COLUMN IF NOT EXISTS placement_image TEXT DEFAULT NULL AFTER delivery_note;

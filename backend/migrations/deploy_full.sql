-- ============================================================
-- 饭师傅小饭桌 - 完整数据库部署脚本
-- 适用于全新部署，一次性创建所有表和初始数据
-- 使用前请先创建数据库：CREATE DATABASE webapp_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- 执行方式：mysql -u root -p webapp_shop < deploy_full.sql
-- ============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- -----------------------------------------------------------
-- 1. 套餐表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    subtitle VARCHAR(200) DEFAULT NULL,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2) DEFAULT NULL,
    per_meal_price DECIMAL(10,2) DEFAULT NULL,
    weeks INT NOT NULL DEFAULT 1,
    days_per_week INT NOT NULL DEFAULT 5,
    dishes_per_day INT NOT NULL DEFAULT 2,
    rice_per_day INT NOT NULL DEFAULT 2,
    description TEXT DEFAULT NULL,
    accent_color VARCHAR(20) DEFAULT 'blue',
    is_active SMALLINT DEFAULT 1,
    sort_order INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 2. 套餐特性表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS plan_features (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plan_id INT NOT NULL,
    icon VARCHAR(100) DEFAULT NULL,
    content VARCHAR(500) NOT NULL,
    sort_order INT DEFAULT 0,
    is_active SMALLINT DEFAULT 1,
    FOREIGN KEY (plan_id) REFERENCES plans(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 3. 预约周期表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS cycles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    plan_code VARCHAR(50) NOT NULL,
    start_date VARCHAR(10) NOT NULL,
    end_date VARCHAR(10) NOT NULL,
    cutoff_at DATETIME DEFAULT NULL,
    capacity INT DEFAULT 50,
    ordered_count INT DEFAULT 0,
    is_open SMALLINT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 4. 菜单表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS menus (
    id INT AUTO_INCREMENT PRIMARY KEY,
    week_start VARCHAR(10) NOT NULL,
    day_index INT NOT NULL,
    dish1 VARCHAR(200) NOT NULL,
    dish2 VARCHAR(200) NOT NULL,
    dish1_id INT DEFAULT NULL,
    dish2_id INT DEFAULT NULL,
    staple VARCHAR(100) DEFAULT '米饭 ×2',
    drink VARCHAR(100) DEFAULT '水 / 饮品 / 汤',
    side VARCHAR(200) DEFAULT NULL,
    note TEXT DEFAULT NULL,
    is_published SMALLINT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_week_day (week_start, day_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 5. 用户表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    wechat VARCHAR(100) DEFAULT NULL,
    suburb VARCHAR(100) DEFAULT NULL,
    address VARCHAR(500) DEFAULT NULL,
    default_note TEXT DEFAULT NULL,
    default_placement_image TEXT DEFAULT NULL,
    total_orders INT DEFAULT 0,
    total_spent DECIMAL(10,2) DEFAULT 0,
    internal_note TEXT DEFAULT NULL,
    google_sub VARCHAR(255) UNIQUE DEFAULT NULL,
    apple_sub VARCHAR(255) UNIQUE DEFAULT NULL,
    email VARCHAR(255) DEFAULT NULL,
    avatar_url VARCHAR(500) DEFAULT NULL,
    last_login DATETIME DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 6. 订单表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    plan_code VARCHAR(50) NOT NULL,
    plan_name VARCHAR(100) NOT NULL,
    cycle_id INT DEFAULT NULL,
    cycle_name VARCHAR(200) NOT NULL,
    cycle_start VARCHAR(10) NOT NULL,
    cycle_end VARCHAR(10) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    original_amount DECIMAL(10,2) DEFAULT NULL,
    discount DECIMAL(10,2) DEFAULT 0,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(30) NOT NULL,
    wechat VARCHAR(100) DEFAULT NULL,
    suburb VARCHAR(100) NOT NULL,
    address VARCHAR(500) NOT NULL,
    delivery_note TEXT DEFAULT NULL,
    placement_image TEXT DEFAULT NULL,
    email VARCHAR(200) DEFAULT NULL,
    unit_number VARCHAR(100) DEFAULT NULL,
    street_address VARCHAR(500) DEFAULT NULL,
    postcode VARCHAR(20) DEFAULT NULL,
    state VARCHAR(50) DEFAULT NULL,
    country VARCHAR(100) DEFAULT NULL,
    drink_choice VARCHAR(30) DEFAULT 'water',
    route_group VARCHAR(10) DEFAULT NULL,
    stop_order INT DEFAULT NULL,
    assigned_driver_id INT DEFAULT NULL,
    pay_method VARCHAR(30) NOT NULL,
    pay_status VARCHAR(30) DEFAULT 'pending',
    redeem_code VARCHAR(50) DEFAULT NULL,
    status VARCHAR(30) DEFAULT 'submitted',
    source VARCHAR(30) DEFAULT 'web',
    internal_note TEXT DEFAULT NULL,
    stripe_session_id VARCHAR(255) DEFAULT NULL,
    stripe_payment_intent VARCHAR(255) DEFAULT NULL,
    pause_from VARCHAR(10) DEFAULT NULL,
    pause_to VARCHAR(10) DEFAULT NULL,
    parent_order_id INT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_orders_phone (phone),
    INDEX idx_orders_status (status),
    INDEX idx_orders_cycle (cycle_start)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 7. 兑换码表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS redeem_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    type VARCHAR(30) NOT NULL,
    amount DECIMAL(10,2) DEFAULT 0,
    applies_to VARCHAR(30) DEFAULT 'all',
    max_use INT DEFAULT 1,
    used_count INT DEFAULT 0,
    bound_phone VARCHAR(30) DEFAULT NULL,
    expires_at DATETIME DEFAULT NULL,
    note TEXT DEFAULT NULL,
    is_active SMALLINT DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_redeem_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 8. 兑换使用记录表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS redeem_usages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL,
    order_no VARCHAR(50) NOT NULL,
    used_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 9. 站点内容表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS site_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    `key` VARCHAR(100) NOT NULL UNIQUE,
    `value` TEXT DEFAULT NULL,
    category VARCHAR(50) DEFAULT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 10. 配送区域表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS delivery_areas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    suburb VARCHAR(100) NOT NULL,
    postcode VARCHAR(20) DEFAULT NULL,
    status VARCHAR(30) DEFAULT 'open',
    sort_order INT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 11. 管理员表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(200) NOT NULL,
    role VARCHAR(30) DEFAULT 'admin',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 12. 短信验证码表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS sms_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone VARCHAR(30) NOT NULL,
    code VARCHAR(6) NOT NULL,
    expires_at DATETIME NOT NULL,
    used TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sms_codes_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 13. 短信配置表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS sms_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    provider VARCHAR(30) NOT NULL UNIQUE,
    credentials TEXT DEFAULT NULL,
    sign_name VARCHAR(100) DEFAULT NULL,
    template_id VARCHAR(100) DEFAULT NULL,
    is_active TINYINT(1) DEFAULT 0,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by VARCHAR(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 14. 邮件验证码表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS email_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    code VARCHAR(6) NOT NULL,
    expires_at DATETIME NOT NULL,
    used TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email_codes_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 15. 用户地址表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_addresses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    label VARCHAR(50) DEFAULT '',
    suburb VARCHAR(100) NOT NULL,
    address VARCHAR(500) NOT NULL,
    unit_number VARCHAR(100) DEFAULT NULL,
    street_address VARCHAR(500) DEFAULT NULL,
    postcode VARCHAR(20) DEFAULT NULL,
    state VARCHAR(50) DEFAULT NULL,
    country VARCHAR(100) DEFAULT NULL,
    delivery_note TEXT DEFAULT NULL,
    placement_image TEXT DEFAULT NULL,
    is_default TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_addresses_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 16. 推荐码表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS referral_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    code VARCHAR(50) NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_referral_codes_code (code),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 17. 推荐记录表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS referral_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    referrer_user_id INT NOT NULL,
    referee_order_no VARCHAR(50) NOT NULL,
    referee_name VARCHAR(100) DEFAULT '',
    status VARCHAR(30) DEFAULT 'pending',
    reward_amount DECIMAL(10,2) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_referral_records_referrer (referrer_user_id),
    FOREIGN KEY (referrer_user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 18. 配送员表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS drivers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(30) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 19. 菜品库表
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS dishes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(30) NOT NULL,
    spice_level INT DEFAULT 0,
    flavor_tags TEXT DEFAULT NULL,
    description TEXT DEFAULT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 20. 每日配送计划表
-- -----------------------------------------------------------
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
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -----------------------------------------------------------
-- 21. 订单修改日志表
-- -----------------------------------------------------------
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

-- -----------------------------------------------------------
-- 22. 批量操作记录表
-- -----------------------------------------------------------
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

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================
-- 初始种子数据
-- ============================================================

-- 社交媒体配置
INSERT IGNORE INTO site_content (`key`, `value`, `category`) VALUES
  ('hero_title', '好好吃饭，营养省心。', 'hero'),
  ('hero_subtitle', '家常口味，不踩雷。精选中式家常菜，菜单每周轮换，少油少盐，铝箔保温袋送到家。', 'hero'),
  ('hero_delivery_note', '悉尼西区 · 工作日配送 · 每天 18:00 前送达', 'hero'),
  ('menu_title', '下周吃什么，', 'menu'),
  ('menu_subtitle', '下周菜单优先展示，也可以切回本周。每周工作日五天，每天一送。', 'menu'),
  ('menu_note', '菜单 = 每天 2 道菜 + 1 份汤或饮品。配送日：工作日（周一到周五）。', 'menu'),
  ('delivery_title', '送到你家', 'delivery'),
  ('delivery_title_accent', '门口。', 'delivery'),
  ('delivery_subtitle', '悉尼西区工作日免费配送，每天 18:00 前送到家门口。', 'delivery'),
  ('social_wechat_id', 'fanshifu2026', 'social'),
  ('social_wechat_qr', '', 'social'),
  ('social_whatsapp_name', '饭师傅', 'social'),
  ('social_whatsapp_qr', '', 'social'),
  ('social_xhs_id', 'fanshifu2026', 'social'),
  ('social_xhs_name', '饭师傅', 'social'),
  ('social_xhs_qr', '', 'social'),
  ('social_service_hint', '有问题？微信联系 fanshifu2026', 'social');

-- 菜品库初始数据
INSERT IGNORE INTO dishes (name, category, spice_level, flavor_tags) VALUES
  ('土豆炖牛肉', 'main', 1, '["家常","炖"]'),
  ('粉蒸排骨', 'main', 1, '["蒸","传统"]'),
  ('辣椒炒肉', 'main', 2, '["湘菜","辣"]'),
  ('红烧鸡腿', 'main', 1, '["红烧","家常"]'),
  ('糖醋里脊', 'main', 0, '["甜酸","经典"]'),
  ('番茄炒蛋', 'secondary', 0, '["家常","快手"]'),
  ('麻婆豆腐', 'tofu', 2, '["川菜","辣"]'),
  ('蒜蓉炒青菜', 'vegetable', 0, '["清淡","素"]'),
  ('干煸四季豆', 'vegetable', 1, '["家常","素"]'),
  ('西红柿蛋花汤', 'secondary', 0, '["汤","清淡"]');

-- ============================================================
-- 部署完成！
-- 管理员账号会在后端首次启动时自动创建（用户名: admin）
-- ============================================================

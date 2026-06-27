#!/bin/bash
# 一键执行所有待迁移 SQL（在线上服务器运行）
# 用法: bash migrate_all.sh
# 或:   bash migrate_all.sh -h 127.0.0.1 -P 3306 -u root -p密码 webapp_shop

set -e

DB_HOST="${1:-127.0.0.1}"
DB_PORT="${2:-3306}"
DB_USER="${3:-root}"
DB_NAME="${4:-webapp_shop}"

echo "=========================================="
echo "  饭师傅 数据库迁移脚本"
echo "  目标: ${DB_USER}@${DB_HOST}:${DB_PORT}/${DB_NAME}"
echo "=========================================="
echo ""

read -sp "请输入数据库密码: " DB_PASS
echo ""
echo ""

MYSQL_CMD="mysql -h${DB_HOST} -P${DB_PORT} -u${DB_USER} -p${DB_PASS} ${DB_NAME}"

echo "[1/10] 执行 003_stripe_fields.sql ..."
$MYSQL_CMD <<'SQL'
ALTER TABLE orders ADD COLUMN IF NOT EXISTS stripe_session_id VARCHAR(255) DEFAULT NULL AFTER internal_note;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS stripe_payment_intent VARCHAR(255) DEFAULT NULL AFTER stripe_session_id;
SQL
echo "  ✓ Stripe 字段已添加"

echo ""
echo "[2/10] 执行 004_user_self_service.sql ..."
$MYSQL_CMD <<'SQL'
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

ALTER TABLE orders ADD COLUMN IF NOT EXISTS pause_from VARCHAR(10) DEFAULT NULL AFTER stripe_payment_intent;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS pause_to VARCHAR(10) DEFAULT NULL AFTER pause_from;
SQL
echo "  ✓ 地址表 + 暂停字段已添加"

echo ""
echo "[3/10] 执行 005_order_flow_fields.sql ..."
$MYSQL_CMD <<'SQL'
ALTER TABLE orders ADD COLUMN IF NOT EXISTS email VARCHAR(200) DEFAULT NULL AFTER placement_image;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS unit_number VARCHAR(100) DEFAULT NULL AFTER email;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS street_address VARCHAR(500) DEFAULT NULL AFTER unit_number;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS postcode VARCHAR(20) DEFAULT NULL AFTER street_address;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS state VARCHAR(50) DEFAULT NULL AFTER postcode;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT NULL AFTER state;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS drink_choice VARCHAR(30) DEFAULT 'water' AFTER country;
SQL
echo "  ✓ 订单流程新字段已添加"

echo ""
echo "[4/10] 执行 006_social_content_seeds.sql ..."
$MYSQL_CMD <<'SQL'
INSERT IGNORE INTO site_content (`key`, `value`, `category`) VALUES
  ('social_wechat_id', 'fanshifu2026', 'social'),
  ('social_wechat_qr', '', 'social'),
  ('social_whatsapp_name', '饭师傅', 'social'),
  ('social_whatsapp_qr', '', 'social'),
  ('social_xhs_id', 'fanshifu2026', 'social'),
  ('social_xhs_name', '饭师傅', 'social'),
  ('social_xhs_qr', '', 'social'),
  ('social_service_hint', '有问题？微信联系 fanshifu2026', 'social');
SQL
echo "  ✓ 社交媒体默认配置已插入"

echo ""
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "[5/10] 执行 007_referral_system.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/007_referral_system.sql"
echo "  ✓ 推荐系统表已创建"

echo ""
echo "[6/10] 执行 008_driver_system.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/008_driver_system.sql"
echo "  ✓ 配送司机表与订单路线字段已添加"

echo ""
echo "[7/10] 执行 009_dish_library.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/009_dish_library.sql"
echo "  ✓ 菜品库与菜单关联字段已添加"

echo ""
echo "[8/10] 执行 010_monthly_parent_order.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/010_monthly_parent_order.sql"
echo "  ✓ 月卡父子订单字段已添加"

echo ""
echo "[9/10] 执行 011_redeem_code_fields.sql 与 012_cms_group_sort.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/011_redeem_code_fields.sql"
$MYSQL_CMD < "${SCRIPT_DIR}/012_cms_group_sort.sql"
echo "  ✓ 兑换码与 CMS 字段已补齐"

echo ""
echo "[10/10] 执行 013_delivery_schedule_system.sql 与 014_delivery_area_postcode.sql ..."
$MYSQL_CMD < "${SCRIPT_DIR}/013_delivery_schedule_system.sql"
$MYSQL_CMD < "${SCRIPT_DIR}/014_delivery_area_postcode.sql"
echo "  ✓ 每日配送计划、修改日志与批量操作表已创建"

echo ""
echo "=========================================="
echo "  全部迁移完成！可以重启后端了。"
echo "=========================================="

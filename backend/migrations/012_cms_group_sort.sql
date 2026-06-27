-- 012: site_content 表增加 group 和 sort_order + 默认数据

DROP PROCEDURE IF EXISTS _add_col;
DELIMITER //
CREATE PROCEDURE _add_col()
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='site_content' AND COLUMN_NAME='group') THEN
    ALTER TABLE site_content ADD COLUMN `group` VARCHAR(50) DEFAULT 'general';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='site_content' AND COLUMN_NAME='sort_order') THEN
    ALTER TABLE site_content ADD COLUMN sort_order INT DEFAULT 0;
  END IF;
END //
DELIMITER ;
CALL _add_col();
DROP PROCEDURE IF EXISTS _add_col;

UPDATE site_content SET `group` = category WHERE category IS NOT NULL AND (`group` IS NULL OR `group` = 'general');

INSERT INTO site_content (`key`, `value`, category, `group`, sort_order) VALUES
  ('hero_title', '好好吃饭，营养省心。', 'hero', 'hero', 1),
  ('hero_subtitle', '家常口味，不踩雷。精选中式家常菜，菜单每周轮换，少油少盐，铝箔保温袋送到家。', 'hero', 'hero', 2),
  ('hero_delivery_note', '悉尼西区 · 工作日配送 · 每天 18:00 前送达', 'hero', 'hero', 3),
  ('hero_btn_primary', '立即预约', 'hero', 'hero', 4),
  ('hero_btn_secondary', '查看下周菜单', 'hero', 'hero', 5),
  ('menu_title', '下周吃什么，', 'menu', 'menu', 1),
  ('menu_subtitle', '下周菜单优先展示，也可以切回本周。每周工作日五天，每天一送。', 'menu', 'menu', 2),
  ('menu_note', '菜单 = 每天 2 道菜 + 1 份汤或饮品。配送日：工作日（周一到周五）。', 'menu', 'menu', 3),
  ('delivery_title', '送到你家', 'delivery', 'delivery', 1),
  ('delivery_title_accent', '门口。', 'delivery', 'delivery', 2),
  ('delivery_subtitle', '悉尼西区工作日免费配送，每天 18:00 前送到家门口。', 'delivery', 'delivery', 3),
  ('about_us_title', '我们到底是谁？', 'about', 'about', 1),
  ('about_us_text', '饭师傅 · 小饭桌是一家位于悉尼西区的预约制家常便当品牌。我们不做即点即送的快餐，也不做预制菜，而是在商业厨房每天现做，为你提前安排好工作日晚餐和次日午餐。', 'about', 'about', 2),
  ('why_us_title', '真的好，才让你省心。', 'why_us', 'why_us', 1),
  ('why_us_text', '不是即点即送的外卖，也不是预制菜。饭师傅 · 小饭桌是预约制家常便当服务，每天在持证商业厨房现做现配，帮你提前安排好工作日晚餐和次日午餐。', 'why_us', 'why_us', 2),
  ('why_us_kitchen', '持证运营的商业厨房，干净、规范，不是家庭厨房或共享厨房。', 'why_us', 'why_us', 3),
  ('why_us_fss', '负责人持有澳洲 FSS（Food Safety Supervisor）证书，按 NSW 食品安全要求操作。', 'why_us', 'why_us', 4),
  ('why_us_healthy', '家常口味，少油少盐，不重调料，适合长期吃。', 'why_us', 'why_us', 5),
  ('contact_wechat', 'fanshifu2026', 'contact', 'contact', 1),
  ('contact_whatsapp', '0433512249', 'contact', 'contact', 2),
  ('contact_email', '', 'contact', 'contact', 3),
  ('footer_text', '好好吃饭，营养省心。悉尼本地预约制家常餐订阅服务。', 'footer', 'footer', 1)
ON DUPLICATE KEY UPDATE
  `value` = VALUES(`value`),
  category = VALUES(category),
  `group` = VALUES(`group`),
  sort_order = VALUES(sort_order);

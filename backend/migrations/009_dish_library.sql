CREATE TABLE IF NOT EXISTS dishes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(30) NOT NULL,
    spice_level INT DEFAULT 0,
    flavor_tags TEXT DEFAULT '[]',
    description TEXT DEFAULT '',
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE menus ADD COLUMN IF NOT EXISTS dish1_id INT DEFAULT NULL;
ALTER TABLE menus ADD COLUMN IF NOT EXISTS dish2_id INT DEFAULT NULL;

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

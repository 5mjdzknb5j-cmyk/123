-- 饭师傅小饭桌 — 数据库 Schema
-- 预约制周餐 / 月餐系统

-- 套餐表（周计划 / 月计划）
CREATE TABLE IF NOT EXISTS plans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,             -- weekly / monthly
  name TEXT NOT NULL,                    -- 基础周计划 / 四周月计划
  subtitle TEXT,                         -- 副标题
  price REAL NOT NULL,                   -- 实际售价
  original_price REAL,                   -- 原价（可选）
  per_meal_price REAL,                   -- 每餐均价
  weeks INTEGER NOT NULL DEFAULT 1,      -- 包含周数
  days_per_week INTEGER NOT NULL DEFAULT 5,
  dishes_per_day INTEGER NOT NULL DEFAULT 2,
  rice_per_day INTEGER NOT NULL DEFAULT 2,
  description TEXT,
  accent_color TEXT DEFAULT 'blue',      -- blue / gold
  is_active INTEGER DEFAULT 1,
  sort_order INTEGER DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 套餐包含内容（前台卡片中那一条条 bullet point）
CREATE TABLE IF NOT EXISTS plan_features (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  plan_id INTEGER NOT NULL,
  icon TEXT,                             -- fontawesome 类名
  content TEXT NOT NULL,                 -- 比如 "每天 2 道家常菜"
  sort_order INTEGER DEFAULT 0,
  is_active INTEGER DEFAULT 1,
  FOREIGN KEY (plan_id) REFERENCES plans(id) ON DELETE CASCADE
);

-- 可预约周期（每个开放周期一行）
CREATE TABLE IF NOT EXISTS cycles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,                    -- "5月18日 - 5月22日" / "5月18日开始，服务至6月12日"
  plan_code TEXT NOT NULL,               -- weekly / monthly
  start_date TEXT NOT NULL,              -- YYYY-MM-DD
  end_date TEXT NOT NULL,                -- YYYY-MM-DD
  cutoff_at DATETIME,                    -- 截止下单时间
  capacity INTEGER DEFAULT 50,           -- 最大接单量
  ordered_count INTEGER DEFAULT 0,       -- 当前订单数
  is_open INTEGER DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 每周菜单（一周 5 天，每天 2 道菜）
CREATE TABLE IF NOT EXISTS menus (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  week_start TEXT NOT NULL,              -- 该周周一日期 YYYY-MM-DD
  day_index INTEGER NOT NULL,            -- 1-5 对应周一到周五
  dish1 TEXT NOT NULL,
  dish2 TEXT NOT NULL,
  staple TEXT DEFAULT '米饭 ×2',         -- 主食
  drink TEXT DEFAULT '水 / 饮品 / 汤',   -- 饮品/汤
  side TEXT,                             -- 酱料 / 小菜
  note TEXT,                             -- 备注
  is_published INTEGER DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(week_start, day_index)
);

-- 订单表
CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  order_no TEXT UNIQUE NOT NULL,         -- FS20260511001
  plan_code TEXT NOT NULL,               -- weekly / monthly
  plan_name TEXT NOT NULL,               -- 快照
  cycle_id INTEGER,
  cycle_name TEXT NOT NULL,              -- 快照
  cycle_start TEXT NOT NULL,
  cycle_end TEXT NOT NULL,
  amount REAL NOT NULL,
  original_amount REAL,
  discount REAL DEFAULT 0,
  -- 客户信息
  customer_name TEXT NOT NULL,
  phone TEXT NOT NULL,
  wechat TEXT,
  suburb TEXT NOT NULL,
  address TEXT NOT NULL,
  delivery_note TEXT,                    -- 配送备注 / 放置说明
  placement_image TEXT,                  -- 放置位置图片 (base64 or url)
  -- 支付
  pay_method TEXT NOT NULL,              -- payid / wechat / alipay / cash / redeem
  pay_status TEXT DEFAULT 'pending',     -- pending / paid / cash_due / refunded
  redeem_code TEXT,
  -- 订单状态
  status TEXT DEFAULT 'submitted',       -- submitted / confirmed / booked / preparing / delivering / completed / cancelled
  -- 元信息
  source TEXT DEFAULT 'web',
  internal_note TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_orders_phone ON orders(phone);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_cycle ON orders(cycle_start);

-- 兑换码表
CREATE TABLE IF NOT EXISTS redeem_codes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,
  type TEXT NOT NULL,                    -- cash_paid 现金已收 / cash_due 现金待收 / discount 折扣 / full 全额 / referral 推广
  amount REAL DEFAULT 0,                 -- 折扣金额（discount 用）
  applies_to TEXT DEFAULT 'all',         -- all / weekly / monthly
  max_use INTEGER DEFAULT 1,
  used_count INTEGER DEFAULT 0,
  bound_phone TEXT,
  expires_at DATETIME,
  note TEXT,
  is_active INTEGER DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_redeem_code ON redeem_codes(code);

-- 兑换码使用记录
CREATE TABLE IF NOT EXISTS redeem_usages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL,
  order_no TEXT NOT NULL,
  used_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 用户表（自动从订单生成）
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  phone TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  wechat TEXT,
  suburb TEXT,
  address TEXT,
  default_note TEXT,
  default_placement_image TEXT,
  total_orders INTEGER DEFAULT 0,
  total_spent REAL DEFAULT 0,
  internal_note TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 站点配置 / 前台内容 (key-value)
CREATE TABLE IF NOT EXISTS site_content (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key TEXT UNIQUE NOT NULL,
  value TEXT,
  category TEXT,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 配送服务区域
CREATE TABLE IF NOT EXISTS delivery_areas (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  suburb TEXT NOT NULL,
  status TEXT DEFAULT 'open',            -- open / coming
  sort_order INTEGER DEFAULT 0
);

-- 管理员账号
CREATE TABLE IF NOT EXISTS admins (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  role TEXT DEFAULT 'admin',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

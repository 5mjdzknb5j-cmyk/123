## 1. 项目脚手架

- [x] 1.1 创建 `backend/` 目录，初始化 Python 项目结构（`app/`、`requirements.txt`、`__init__.py`）
- [x] 1.2 创建 `frontend/` 目录，`npm create vue@latest` 初始化 Vue 3 + TypeScript + Vite 项目
- [x] 1.3 前端安装依赖：Element Plus、Pinia、Vue Router、Axios
- [x] 1.4 后端安装依赖：fastapi、uvicorn、sqlalchemy[asyncio]、aiomysql、python-jose[cryptography]、passlib[bcrypt]、python-dotenv、pydantic-settings

## 2. 后端 — 数据库与模型

- [x] 2.1 创建 `backend/app/config.py`，使用 Pydantic Settings 从 .env 读取配置
- [x] 2.2 创建 `backend/app/database.py`，async SQLAlchemy engine + sessionmaker
- [x] 2.3 创建 `backend/app/models/plan.py`（plans + plan_features 表映射）
- [x] 2.4 创建 `backend/app/models/cycle.py`（cycles 表映射）
- [x] 2.5 创建 `backend/app/models/menu.py`（menus 表映射）
- [x] 2.6 创建 `backend/app/models/order.py`（orders 表映射）
- [x] 2.7 创建 `backend/app/models/redeem.py`（redeem_codes + redeem_usages 表映射）
- [x] 2.8 创建 `backend/app/models/user.py`（users 表映射）
- [x] 2.9 创建 `backend/app/models/content.py`（site_content 表映射）
- [x] 2.10 创建 `backend/app/models/area.py`（delivery_areas 表映射）
- [x] 2.11 创建 `backend/app/models/admin.py`（admins 表映射）

## 3. 后端 — 认证

- [x] 3.1 创建 `backend/app/auth.py`（JWT sign/verify + bcrypt verify + FastAPI Depends）
- [x] 3.2 创建 `backend/app/schemas/auth.py`（LoginRequest、LoginResponse Pydantic 模型）

## 4. 后端 — 前台 API

- [x] 4.1 创建 `backend/app/schemas/` 目录，定义前台 API 的 Request/Response 模型
- [x] 4.2 创建 `backend/app/routers/public.py`，实现 GET /api/plans（套餐 + features）
- [x] 4.3 实现 GET /api/cycles（可选 plan 筛选）
- [x] 4.4 实现 GET /api/menus/current 和 GET /api/menus
- [x] 4.5 实现 GET /api/delivery-areas
- [x] 4.6 实现 GET /api/content
- [x] 4.7 实现 POST /api/redeem/validate（兑换码校验全部逻辑）
- [x] 4.8 实现 POST /api/orders（含订单号生成、cycle 计数、user upsert、兑换码消耗）
- [x] 4.9 实现 GET /api/orders/lookup 和 GET /api/orders/mine

## 5. 后端 — 后台 API

- [x] 5.1 创建 `backend/app/routers/admin.py`，实现 POST /api/admin/login
- [x] 5.2 实现 JWT 中间件（FastAPI Depends，排除 login 路径）
- [x] 5.3 实现 GET /api/admin/dashboard（订单统计 + 近期预约 + 开放周期）
- [x] 5.4 实现订单管理：GET/PATCH/DELETE /api/admin/orders
- [x] 5.5 实现套餐管理：GET/PATCH /api/admin/plans + plan-features CRUD
- [x] 5.6 实现周期管理：GET/POST/PATCH/DELETE /api/admin/cycles
- [x] 5.7 实现菜单管理：GET/POST/DELETE /api/admin/menus
- [x] 5.8 实现兑换码管理：GET/POST/PATCH /api/admin/redeem-codes + batch
- [x] 5.9 实现备餐统计：GET /api/admin/prep-summary
- [x] 5.10 实现配送管理：GET /api/admin/delivery
- [x] 5.11 实现用户管理：GET/PATCH /api/admin/users
- [x] 5.12 实现财务统计：GET /api/admin/finance
- [x] 5.13 实现内容管理：GET/PATCH /api/admin/content
- [x] 5.14 实现区域管理：GET/POST/PATCH/DELETE /api/admin/areas

## 6. 后端 — 入口与中间件

- [x] 6.1 创建 `backend/app/main.py`（FastAPI app、CORS、缓存头中间件、挂载路由）
- [x] 6.2 创建 `backend/Dockerfile`（Python 3.11-slim、pip install、uvicorn 启动）
- [ ] 6.3 用 curl 逐一验证所有后端 API 端点与现有系统响应格式一致

## 7. 前端 — 基础架构

- [x] 7.1 配置 Vue Router（前台路由 `/`、`/lookup` + 后台路由 `/admin/*`）
- [x] 7.2 配置 Pinia stores（auth、plans、orders、content）
- [x] 7.3 创建 `frontend/src/api/client.ts`（Axios 实例、baseURL、JWT 拦截器、401 处理）
- [x] 7.4 创建 `frontend/src/api/public.ts` 和 `admin.ts`（API 调用函数）
- [x] 7.5 配置 Element Plus 按需导入
- [x] 7.6 创建 `styles/variables.css`（webapp2 设计 token：--blue、--warm、SF Pro 字体栈、圆角/阴影体系）
- [x] 7.7 创建 `styles/base.css`（全局重置、排版）和 `styles/animations.css`（揭示/光环/进度动画）
- [x] 7.8 创建 `composables/useReveal.ts`（IntersectionObserver 揭示动画）和 `composables/useCountUp.ts`（数字递增动效）

## 8. 前端 — 前台页面（webapp2 Apple 沉浸式风格）

- [x] 8.1 创建 `HomeView.vue` 主框架（组合以下组件 + 滚动事件监听）
- [x] 8.2 创建 `ScrollProgress.vue`（顶部蓝色渐变滚动进度条）
- [x] 8.3 创建 `CapsuleNav.vue`（胶囊毛玻璃导航栏 + 滚动缩放 + section 高亮）
- [x] 8.4 创建 `HeroSection.vue`（左文右图 + 3 浮动标签 + 数字动效统计栏 + 图片微视差）
- [x] 8.5 创建 `UspGrid.vue`（4 卡片价值主张：少油少盐/现炒现做/铝箔保温/免费配送 + 揭示动画）
- [x] 8.6 创建 `BrandSection.vue`（沉浸 Logo 光环/光圈动效 + 3 编号要点）
- [x] 8.7 创建 `PlanCard.vue`（周卡/月卡卡片 + 内嵌菜单预览 + 套餐包含清单）
- [x] 8.8 创建 `MenuTabs.vue`（独立菜单区块 + 4 周 Tab 切换 + 菜品卡片）
- [x] 8.9 创建 `HowSteps.vue`（3 步使用流程卡片 + 揭示动画）
- [x] 8.10 创建 `DeliveryArea.vue`（Select 下拉 suburb 选择 + 状态提示 + 4 信息卡片）
- [x] 8.11 创建 `RedeemSection.vue`（兑换码独立区块 + 输入验证 + 演示码提示）
- [x] 8.12 创建 `SiteFooter.vue`（4 列页脚 + 版权行）
- [x] 8.13 创建 `OrderModal.vue`（3 步下单弹窗：确认套餐 → 配送信息 → 支付方式/兑换码 → 成功页）
- [x] 8.14 创建 `LoginModal.vue`（社交登录弹窗：Apple/Google/微信/手机号）
- [x] 8.15 创建 `OrderLookupView.vue`（订单查询页）
- [x] 8.16 实现移动端响应式适配（Hero 堆叠、导航折叠、卡片单列）

## 9. 前端 — 后台页面

- [x] 9.1 创建 `admin/LoginView.vue`（登录表单）
- [x] 9.2 创建后台布局组件 `AdminLayout.vue`（侧边栏 + 顶栏 + 内容区）
- [x] 9.3 创建 `admin/DashboardView.vue`（数据卡片 + 统计）
- [x] 9.4 创建 `admin/OrdersView.vue`（El-Table + 搜索 + 状态推进 + 详情弹窗）
- [x] 9.5 创建 `admin/MenusView.vue`（按周编辑菜单表单）
- [x] 9.6 创建 `admin/PlansView.vue`（套餐编辑 + features 管理）
- [x] 9.7 创建 `admin/CyclesView.vue`（周期 CRUD 表格）
- [x] 9.8 创建 `admin/RedeemView.vue`（兑换码列表 + 批量生成）
- [x] 9.9 创建 `admin/PrepView.vue`（备餐统计展示）
- [x] 9.10 创建 `admin/DeliveryView.vue`（配送清单 + 拨号 + 地图链接）
- [x] 9.11 创建 `admin/UsersView.vue`（用户列表）
- [x] 9.12 创建 `admin/FinanceView.vue`（财务汇总 + 现金待收清单）
- [x] 9.13 创建 `admin/AreasView.vue`（配送区域管理）
- [x] 9.14 创建 `admin/ContentView.vue`（前台文案编辑）

## 10. 部署

- [x] 10.1 创建前端 Nginx 配置（SPA try_files + /api 反代 + 静态资源缓存）
- [x] 10.2 创建前端 Dockerfile（Node 构建 + Nginx 运行）
- [x] 10.3 创建根目录 `docker-compose.yml`（nginx + backend 容器 + 1panel-network）
- [x] 10.4 更新 `deploy.sh` 适配新架构
- [x] 10.5 更新 `.env.example` 和 `README.md`

## 11. 清理

- [ ] 11.1 删除 `src/` 目录（server.ts、app.ts、db.ts、jwt.ts、routes/、pages/、renderer.tsx、index.tsx）
- [ ] 11.2 删除 `public/static/`（app.js、admin.js、style.css、admin.css）
- [ ] 11.3 删除根目录遗留文件（tsup.config.ts、tsconfig.json、ecosystem.config.cjs、wrangler.jsonc、vite.config.ts）
- [ ] 11.4 删除根目录 `package.json`、`package-lock.json`、`node_modules/`
- [ ] 11.5 删除 `scripts/migrate.js`、`scripts/seed.js`（如需保留种子脚本则迁移到 Python）
- [ ] 11.6 删除 `migrations/0001_initial_schema.sql`（SQLite 旧版 schema）
- [x] 11.7 验证 `.gitignore` 更新（Python venv、__pycache__、node_modules、dist）

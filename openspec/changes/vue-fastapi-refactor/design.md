## Context

当前系统是一个 Hono (Node.js) 全栈单体应用，为悉尼本地预约制周餐/月餐服务提供前台展示和后台管理。已部署到 VPS (Docker) + MySQL 8.4 + 1Panel (OpenResty) + Cloudflare CDN。

现有核心资产：
- 11 张 MySQL 表，schema 稳定，已有生产数据
- 40+ 个 REST API 端点（前台 10 + 后台 30+），JSON 格式已定型
- 前台苹果风设计（CSS 变量体系、动效、Mobile First）
- 后台 12 个管理模块的完整业务逻辑

约束：
- 服务器已运行 1Panel + MySQL 8.4 + OpenResty，不可变更基础设施
- Cloudflare CDN 已配置缓存规则
- 迁移期间需保持服务可用（先搭建新版，验证后切换）

## Goals / Non-Goals

**Goals:**
- 前后端完全分离，独立构建、独立部署
- 前端迁移到 Vue 3 + TypeScript，组件化、类型安全
- 后端迁移到 FastAPI + SQLAlchemy，Python 技术栈
- API 路径和响应格式保持兼容，数据库零迁移
- 后台引入 Element Plus，提升开发效率和 UI 一致性
- 前台保持现有苹果风设计风格
- Docker 多容器部署（Nginx + Uvicorn）

**Non-Goals:**
- 不改变数据库 schema（11 张表保持不变）
- 不引入新的业务功能（纯技术重构）
- 不迁移到微服务架构
- 不接入支付 SDK（后续独立变更）
- 不更换 Cloudflare CDN 配置

## Decisions

### 1. 前端框架：Vue 3 + Composition API

**选择**: Vue 3 + `<script setup>` + TypeScript

**替代方案**:
- React：生态更大，但 Vue 对中文社区更友好，Element Plus 生态成熟
- Nuxt：SSR 对本项目无必要，纯 SPA 更简单

**理由**: Vue 3 Composition API 组件化能力强，Element Plus 提供完整后台组件，Pinia 状态管理轻量。

### 2. 后端框架：FastAPI + SQLAlchemy 2.0

**选择**: FastAPI + SQLAlchemy 2.0 (async) + Pydantic v2

**替代方案**:
- Django REST：过重，ORM 迁移工具对已有数据库反而是负担
- Flask：缺少自动文档和类型校验
- 保留 Hono：团队不熟悉 TypeScript

**理由**: FastAPI 自带 OpenAPI 文档、请求校验、async 支持。SQLAlchemy 2.0 的 `automap_base` 或手写 Model 可直接映射现有表。

### 3. ORM 策略：手写 Model 映射现有表

**选择**: 手写 SQLAlchemy Model，不使用 Alembic 迁移

**理由**: 数据库 schema 已稳定，11 张表结构不变。手写 Model 更精确控制映射，避免 Alembic 自动生成不必要的迁移文件。

### 4. 前端路由与组件结构

UI 设计蓝本：以 webapp2 的 Apple 沉浸式风格为基准（胶囊毛玻璃导航、左文右图 Hero、品牌光环动效、套餐内嵌菜单预览、4 周 Tab 菜单、3 步下单弹窗）。后台使用 Element Plus。

```
frontend/
├── src/
│   ├── router/
│   │   └── index.ts
│   ├── views/
│   │   ├── HomeView.vue           # 前台首页（组合以下组件）
│   │   ├── OrderLookupView.vue    # 订单查询
│   │   └── admin/
│   │       ├── LoginView.vue
│   │       ├── DashboardView.vue
│   │       ├── OrdersView.vue
│   │       ├── MenusView.vue
│   │       ├── PlansView.vue
│   │       ├── CyclesView.vue
│   │       ├── RedeemView.vue
│   │       ├── PrepView.vue
│   │       ├── DeliveryView.vue
│   │       ├── UsersView.vue
│   │       ├── FinanceView.vue
│   │       ├── AreasView.vue
│   │       └── ContentView.vue
│   ├── components/
│   │   ├── public/                # 前台组件（webapp2 风格）
│   │   │   ├── ScrollProgress.vue # 顶部滚动进度条
│   │   │   ├── CapsuleNav.vue     # 胶囊毛玻璃导航栏
│   │   │   ├── HeroSection.vue    # 左文右图 Hero + 浮动标签 + 数字动效
│   │   │   ├── UspGrid.vue        # 4 卡片价值主张
│   │   │   ├── BrandSection.vue   # 品牌沉浸 Logo 光环 + 3 要点
│   │   │   ├── PlanCard.vue       # 套餐卡片（内嵌菜单预览）
│   │   │   ├── MenuTabs.vue       # 4 周 Tab 切换菜单
│   │   │   ├── HowSteps.vue       # 3 步使用流程
│   │   │   ├── DeliveryArea.vue   # Select 下拉 + 4 信息卡
│   │   │   ├── RedeemSection.vue  # 兑换码独立区块
│   │   │   ├── SiteFooter.vue     # 4 列页脚
│   │   │   ├── OrderModal.vue     # 3 步下单弹窗
│   │   │   ├── LoginModal.vue     # 社交登录弹窗
│   │   │   └── CountUp.vue        # 数字递增动效组件
│   │   └── admin/                 # 后台组件（Element Plus）
│   ├── composables/
│   │   ├── useReveal.ts           # IntersectionObserver 揭示动画
│   │   ├── useCountUp.ts          # 数字动效 composable
│   │   └── useScrollProgress.ts   # 滚动进度跟踪
│   ├── stores/
│   │   ├── auth.ts                # JWT token 管理
│   │   ├── plans.ts
│   │   ├── orders.ts
│   │   └── content.ts
│   ├── styles/
│   │   ├── variables.css          # webapp2 设计 token
│   │   ├── base.css               # 全局重置和排版
│   │   └── animations.css         # 揭示/光环/进度动画
│   └── api/
│       ├── client.ts              # Axios 实例（baseURL、拦截器）
│       ├── public.ts              # 前台 API 调用
│       └── admin.ts               # 后台 API 调用
```

### 5. 后端目录结构

```
backend/
├── app/
│   ├── main.py                    # FastAPI app + CORS + 路由挂载
│   ├── config.py                  # Pydantic Settings（从 .env 读取）
│   ├── database.py                # async SQLAlchemy engine + session
│   ├── auth.py                    # JWT sign/verify + bcrypt + 依赖注入
│   ├── models/
│   │   ├── __init__.py
│   │   ├── plan.py                # plans + plan_features
│   │   ├── cycle.py
│   │   ├── menu.py
│   │   ├── order.py
│   │   ├── redeem.py              # redeem_codes + redeem_usages
│   │   ├── user.py
│   │   ├── content.py             # site_content
│   │   ├── area.py                # delivery_areas
│   │   └── admin.py               # admins
│   ├── schemas/
│   │   ├── plan.py
│   │   ├── order.py
│   │   ├── auth.py
│   │   └── ...                    # 每个模块的 Request/Response schema
│   └── routers/
│       ├── public.py              # /api/* 前台端点
│       └── admin.py               # /api/admin/* 后台端点
├── requirements.txt
├── Dockerfile
└── .env
```

### 6. 部署架构

```
docker-compose.yml:
  nginx:       → 前端 dist/ 静态文件 + 反代 /api → backend:8000
  backend:     → uvicorn app.main:app --host 0.0.0.0 --port 8000
  (mysql 由 1Panel 管理，通过 1panel-network 连接)
```

Nginx 配置：
- `/` → 前端 SPA（try_files $uri /index.html）
- `/admin` → 同一 SPA（Vue Router history mode）
- `/api/` → proxy_pass http://backend:8000

### 7. 认证迁移

**当前**: 自实现 HS256 JWT (Node.js crypto) + bcryptjs
**目标**: `python-jose[cryptography]` + `passlib[bcrypt]`

JWT Claims 保持一致：`{ sub, role, username, iat, exp }`。迁移期间可能需要重新 seed 管理员密码（Python bcrypt 与 Node bcryptjs 兼容）。

## Risks / Trade-offs

- **[风险] 迁移期间服务中断** → 新旧版本并行运行，验证通过后一次切换 Nginx 指向
- **[风险] API 行为不一致** → 对照现有端点逐个实现，用相同 curl 命令验证请求/响应格式
- **[风险] bcrypt hash 兼容性** → Node.js `bcryptjs` 和 Python `passlib` 使用相同的 `$2b$` 格式，兼容无问题
- **[权衡] Element Plus 增加前端体积** → 按需导入，Tree-shaking 控制 bundle 大小
- **[权衡] Python 运行时性能低于 Node.js** → 对本项目体量（< 100 并发）无影响，async FastAPI 足够
- **[权衡] 两套语言维护** → 前端 TypeScript + 后端 Python 是业界常见模式，团队已熟悉

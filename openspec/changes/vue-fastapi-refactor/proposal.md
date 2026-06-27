## Why

当前项目是 Hono + 原生 JS/CSS 的全栈单体应用，前端无框架（3674 行手写 DOM 操作），后端与前端模板耦合在同一个 Node.js 进程中。这带来三个核心问题：

1. **前端维护成本高**：865 行的 `admin.js` 用字符串拼接 HTML，新增功能需要大量重复代码，缺乏组件化和类型安全
2. **技术栈不统一**：团队更熟悉 Python 后端和 Vue 前端，当前 TypeScript/Hono 组合增加了学习和维护成本
3. **前后端强耦合**：页面 HTML 由服务端字符串模板生成（`pages/home.ts`、`pages/admin.ts`），无法独立部署和迭代

## What Changes

- **BREAKING** 后端从 Hono (Node.js/TypeScript) 迁移到 FastAPI (Python)，所有 40+ 个 API 端点 1:1 重写
- **BREAKING** 前端从原生 JS 迁移到 Vue 3 + Vite + TypeScript，前台和后台拆为独立 SPA
- 前后端分离到独立目录（`frontend/` 和 `backend/`），可独立构建部署
- 后台管理界面引入 Element Plus 组件库，替代手写 DOM
- 前台保持苹果风极简设计，用 Vue 组件重写
- 数据库不变（MySQL 8.4，11 张表，schema 完全复用）
- 认证机制保持 JWT + bcrypt，从自实现迁移到 Python `python-jose` + `passlib`
- 删除所有遗留/无用代码（Cloudflare Workers 入口、Vite/Wrangler 配置、PM2 配置、D1 兼容层）
- 部署改为 Docker Compose 多容器：Nginx（前端静态 + 反代）+ Uvicorn（FastAPI）+ MySQL

## Capabilities

### New Capabilities
- `vue-frontend-public`: 前台 Vue SPA（首页、套餐展示、菜单预告、配送区域、下单流程、订单查询、FAQ、联系方式）
- `vue-frontend-admin`: 后台 Vue SPA（登录、12 个管理模块的视图/表单/列表/统计图表）
- `fastapi-backend`: FastAPI 后端（SQLAlchemy ORM、Pydantic schema、JWT 鉴权、前台 + 后台全部 API）
- `docker-deployment`: 多容器 Docker 部署（Nginx + Uvicorn + 现有 MySQL）

### Modified Capabilities

## Impact

- **代码**：删除整个 `src/`、`public/static/`，替换为 `frontend/` 和 `backend/` 两个独立项目
- **API**：路径和 JSON 格式保持兼容，鉴权从自定义 JWT 实现改为 `python-jose`
- **依赖**：Node.js 运行时替换为 Python 3.11+；前端新增 Vue 3、Element Plus、Pinia、Axios
- **部署**：Dockerfile 重写为多阶段多容器；`deploy.sh` 需更新
- **数据库**：无变化，复用现有 MySQL schema 和数据
- **CDN**：Cloudflare 缓存规则不变

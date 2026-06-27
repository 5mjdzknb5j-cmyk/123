## ADDED Requirements

### Requirement: FastAPI 应用入口
系统 SHALL 使用 FastAPI 框架提供 REST API，支持 CORS、JSON 响应、OpenAPI 自动文档。

#### Scenario: API 文档可访问
- **WHEN** 访问 `/docs`
- **THEN** 显示 Swagger UI，列出所有端点

### Requirement: SQLAlchemy ORM 映射
系统 SHALL 使用 SQLAlchemy 2.0 映射现有 MySQL 11 张表，不创建/修改任何表结构。

#### Scenario: 模型匹配现有 schema
- **WHEN** 应用启动
- **THEN** SQLAlchemy Model 与 MySQL 表结构完全对应，无需 Alembic 迁移

### Requirement: JWT 认证
系统 SHALL 使用 `python-jose` 实现 HS256 JWT，Claims 为 `{ sub, role, username, iat, exp }`。

#### Scenario: 登录获取 token
- **WHEN** POST `/api/admin/login` 传入正确凭据
- **THEN** 返回 `{ ok: true, data: { token, role, username } }`

#### Scenario: Token 验证
- **WHEN** 请求 `/api/admin/*`（除 login 外）携带 `Authorization: Bearer <token>`
- **THEN** 验证签名和过期时间，失败返回 `{ ok: false, msg: "token 无效或已过期" }` 401

### Requirement: bcrypt 密码兼容
系统 SHALL 使用 `passlib[bcrypt]` 验证密码，MUST 兼容现有 Node.js bcryptjs 生成的 `$2b$` hash。

#### Scenario: 验证现有密码
- **WHEN** 用 Python passlib 校验现有 admins 表中的 bcrypt hash
- **THEN** 验证通过，无需重置密码

### Requirement: 前台 API 端点
系统 SHALL 实现以下 10 个前台端点，路径和响应格式与现有系统一致。

#### Scenario: GET /api/plans
- **WHEN** 请求套餐列表
- **THEN** 返回 `{ ok: true, data: [{ id, code, name, ..., features: [...] }] }`

#### Scenario: POST /api/orders
- **WHEN** 提交订单（含 plan、cycle、customer 信息、placement_image）
- **THEN** 创建订单、更新 cycle ordered_count、upsert user，返回 `{ ok: true, data: { order_no } }`

#### Scenario: POST /api/redeem/validate
- **WHEN** 提交兑换码验证
- **THEN** 校验有效性、使用次数、绑定手机、过期时间，返回折扣信息

### Requirement: 后台 API 端点
系统 SHALL 实现 30+ 个后台管理端点，覆盖 12 个模块的完整 CRUD。

#### Scenario: GET /api/admin/dashboard
- **WHEN** 请求看板数据
- **THEN** 返回订单统计、近期预约、开放周期

#### Scenario: CRUD 端点格式一致
- **WHEN** 调用任意后台 CRUD 端点
- **THEN** 成功返回 `{ ok: true, data?: ... }`，失败返回 `{ ok: false, msg: "..." }`

### Requirement: 缓存控制头
系统 SHALL 为 API 响应设置 `Cache-Control: no-store` 和 `CDN-Cache-Control: no-store`。

#### Scenario: API 响应不被 CDN 缓存
- **WHEN** 任意 `/api/*` 请求返回
- **THEN** 响应头包含 `Cache-Control: no-store, no-cache, must-revalidate` 和 `CDN-Cache-Control: no-store`

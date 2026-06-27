## ADDED Requirements

### Requirement: 管理员登录
系统 SHALL 提供 JWT 登录页面，登录后跳转管理后台。

#### Scenario: 成功登录
- **WHEN** 管理员输入正确的用户名和密码
- **THEN** 调用 `POST /api/admin/login` 获取 JWT，存入 Pinia store 和 localStorage，跳转到 Dashboard

#### Scenario: Token 过期自动退出
- **WHEN** 任意 API 返回 401
- **THEN** 清除 token 并跳转到登录页

### Requirement: 数据看板
系统 SHALL 使用 Element Plus 卡片和图表展示经营概况。

#### Scenario: 看板数据展示
- **WHEN** 管理员进入 Dashboard
- **THEN** 调用 `GET /api/admin/dashboard` 显示订单总数、已收/待收金额、周/月计划占比、近期预约

### Requirement: 订单管理
系统 SHALL 提供订单列表、搜索、筛选、状态推进功能。

#### Scenario: 搜索订单
- **WHEN** 管理员输入订单号/姓名/手机号/suburb
- **THEN** 调用 `GET /api/admin/orders?search=xxx` 过滤订单列表

#### Scenario: 更新订单状态
- **WHEN** 管理员修改订单状态或支付状态
- **THEN** 调用 `PATCH /api/admin/orders/:id` 更新

### Requirement: 菜单管理
系统 SHALL 提供按周编辑 Day1–Day5 菜品的界面。

#### Scenario: 创建一周菜单
- **WHEN** 管理员选择周开始日期并填写 5 天菜品
- **THEN** 对每天调用 `POST /api/admin/menus` 进行 upsert

### Requirement: 套餐管理
系统 SHALL 提供套餐价格、内容编辑功能。

#### Scenario: 修改套餐价格
- **WHEN** 管理员编辑套餐字段
- **THEN** 调用 `PATCH /api/admin/plans/:id` 更新

#### Scenario: 增删套餐卖点
- **WHEN** 管理员增加或删除 feature
- **THEN** 调用 `POST/DELETE /api/admin/plan-features` 操作

### Requirement: 预约周期管理
系统 SHALL 提供周期的创建、编辑、开关功能。

#### Scenario: 创建新周期
- **WHEN** 管理员填写周期信息
- **THEN** 调用 `POST /api/admin/cycles` 创建

### Requirement: 兑换码管理
系统 SHALL 提供兑换码创建、批量生成、启停功能。

#### Scenario: 批量生成兑换码
- **WHEN** 管理员指定数量和类型
- **THEN** 调用 `POST /api/admin/redeem-codes/batch` 批量生成

### Requirement: 备餐统计
系统 SHALL 按周期统计每天备餐份数。

#### Scenario: 查看备餐统计
- **WHEN** 管理员选择周开始日期
- **THEN** 调用 `GET /api/admin/prep-summary?date=xxx` 显示每天人数、菜品、米饭、饮品份数

### Requirement: 配送管理
系统 SHALL 按 suburb 分组显示配送清单。

#### Scenario: 查看配送清单
- **WHEN** 管理员选择日期
- **THEN** 调用 `GET /api/admin/delivery?date=xxx` 按 suburb 分组显示，支持一键拨号和 Google Maps 导航

### Requirement: 用户管理
系统 SHALL 展示用户列表及其累计订单数、消费金额。

#### Scenario: 查看用户列表
- **WHEN** 管理员进入用户管理
- **THEN** 调用 `GET /api/admin/users` 显示用户列表

### Requirement: 财务统计
系统 SHALL 展示收入汇总、按支付方式统计、现金待收清单。

#### Scenario: 查看财务数据
- **WHEN** 管理员进入财务统计
- **THEN** 调用 `GET /api/admin/finance` 显示已收、待收、按方式统计

### Requirement: 配送区域管理
系统 SHALL 提供 suburb 的增删改功能。

#### Scenario: 新增配送区域
- **WHEN** 管理员添加 suburb
- **THEN** 调用 `POST /api/admin/areas` 创建

### Requirement: 前台内容编辑
系统 SHALL 提供所有前台文案的在线编辑功能。

#### Scenario: 修改文案
- **WHEN** 管理员编辑某个 key 的 value
- **THEN** 调用 `PATCH /api/admin/content/:key` 更新

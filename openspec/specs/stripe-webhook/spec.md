# stripe-webhook Specification

## Purpose
TBD - created by archiving change stripe-payment. Update Purpose after archive.
## Requirements
### Requirement: Stripe Webhook 端点
系统 SHALL 提供统一 Webhook 端点接收 Stripe 事件通知，兼容 Checkout 和 Elements 两种模式。

#### Scenario: 接收 checkout.session.completed 事件
- **WHEN** Stripe 发送 `checkout.session.completed` 事件到 `POST /api/payment/webhook`
- **THEN** 系统验证 Webhook 签名（使用 `STRIPE_WEBHOOK_SECRET`）
- **THEN** 从 `session.metadata.order_no` 获取订单号
- **THEN** 将对应订单的 `pay_status` 更新为 `paid`，`stripe_payment_intent` 更新为 session 的 `payment_intent`

#### Scenario: 接收 payment_intent.succeeded 事件
- **WHEN** Stripe 发送 `payment_intent.succeeded` 事件到 `POST /api/payment/webhook`
- **THEN** 系统验证 Webhook 签名
- **THEN** 从 `payment_intent.metadata.order_no` 获取订单号
- **THEN** 将对应订单的 `pay_status` 更新为 `paid`

#### Scenario: 签名验证失败
- **WHEN** Webhook 请求签名验证失败
- **THEN** 返回 HTTP 400，不处理任何业务逻辑

#### Scenario: 幂等处理
- **WHEN** 同一事件被重复发送
- **THEN** 如果订单 `pay_status` 已为 `paid`，跳过更新，返回 HTTP 200

#### Scenario: 订单不存在
- **WHEN** Webhook 中的 `order_no` 在数据库中不存在
- **THEN** 记录错误日志，返回 HTTP 200（避免 Stripe 重试）

### Requirement: Webhook 安全配置
Webhook 端点 SHALL 使用 Stripe 签名验证确保请求真实性。

#### Scenario: 配置验证
- **WHEN** 系统启动且 `STRIPE_WEBHOOK_SECRET` 已配置
- **THEN** Webhook 端点正常工作，使用该 secret 验证每个请求

#### Scenario: 原始 Body 处理
- **WHEN** Webhook 请求到达
- **THEN** 端点 MUST 使用原始 request body（非 JSON 解析后的）进行签名验证


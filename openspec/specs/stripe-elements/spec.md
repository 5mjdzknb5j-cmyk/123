# stripe-elements Specification

## Purpose
TBD - created by archiving change stripe-payment. Update Purpose after archive.
## Requirements
### Requirement: Create PaymentIntent for Elements
系统 SHALL 提供 API 创建 Stripe PaymentIntent 供内嵌支付使用。

#### Scenario: 创建 PaymentIntent
- **WHEN** 前端请求 `POST /api/payment/create-intent` 传入 `{order_no}`
- **THEN** 后端校验订单存在且 `pay_status=pending`
- **THEN** 创建 PaymentIntent（`amount` 为订单金额×100 取整, `currency=aud`, `metadata` 含 `order_no`）
- **THEN** 更新订单 `stripe_payment_intent` 字段
- **THEN** 返回 `{client_secret, payment_intent_id}`

#### Scenario: 订单已支付
- **WHEN** 请求创建 PaymentIntent 但订单 `pay_status` 已为 `paid`
- **THEN** 返回错误 "该订单已支付"

#### Scenario: 订单不存在
- **WHEN** 请求创建 PaymentIntent 但 `order_no` 不存在
- **THEN** 返回 HTTP 404

### Requirement: 前端内嵌 Payment Element
OrderModal SHALL 在选择"在线支付"后渲染 Stripe Payment Element。

#### Scenario: 渲染支付表单
- **WHEN** 用户在步骤3 选择"在线支付"
- **THEN** 展示 Stripe Payment Element（统一输入框：卡号/有效期/CVC + 钱包支付按钮）
- **THEN** 如果浏览器/设备支持 Apple Pay 或 Google Pay，Payment Element 自动显示对应按钮

#### Scenario: 确认支付（Elements 模式）
- **WHEN** 用户填写完卡号信息并点击"确认下单"
- **THEN** 前端先调用 `POST /api/orders` 创建订单
- **THEN** 再调用 `POST /api/payment/create-intent` 获取 `client_secret`
- **THEN** 调用 `stripe.confirmPayment({clientSecret, elements, redirect: 'if_required'})`
- **THEN** 如果支付成功，原地显示成功状态（step=4）

#### Scenario: 支付失败（Elements 模式）
- **WHEN** `stripe.confirmPayment()` 返回错误
- **THEN** 在支付表单下方显示错误信息（如"卡号无效"/"余额不足"）
- **THEN** 用户可以重新输入并重试

### Requirement: Payment Config API
系统 SHALL 提供端点返回前端所需的 Stripe 配置。

#### Scenario: 获取配置
- **WHEN** 前端请求 `GET /api/payment/config`
- **THEN** 返回 `{stripe_enabled: bool, publishable_key: string}`
- **THEN** `stripe_enabled` 为 `STRIPE_PUBLISHABLE_KEY` 非空时 `true`

### Requirement: 跳转入口
Payment Element 区域 SHALL 同时提供 Checkout 跳转入口。

#### Scenario: 用户选择跳转支付
- **WHEN** 用户点击"使用 Stripe 安全页面支付"链接
- **THEN** 走 Checkout Session 跳转流程（调用 `POST /api/payment/create-session`）


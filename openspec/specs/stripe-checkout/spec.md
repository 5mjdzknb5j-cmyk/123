# stripe-checkout Specification

## Purpose
TBD - created by archiving change stripe-payment. Update Purpose after archive.
## Requirements
### Requirement: Create Stripe Checkout Session
当用户选择在线支付时，系统 SHALL 通过 Stripe API 创建 Checkout Session 并返回支付页面 URL。

#### Scenario: 用户选择 Stripe 支付并提交订单
- **WHEN** 用户在 OrderModal 选择 `pay_method=stripe` 并提交订单
- **THEN** 后端创建订单（`pay_status=pending`），同时创建 Stripe Checkout Session，返回 `checkout_url`
- **THEN** 前端自动跳转到 Stripe 支付页面

#### Scenario: Checkout Session 创建参数
- **WHEN** 后端调用 `stripe.checkout.Session.create()`
- **THEN** Session MUST 包含：`mode=payment`, `currency=aud`, `line_items` 含订单金额和套餐名称, `success_url` 带 `order_no`, `cancel_url`, `metadata` 含 `order_no`
- **THEN** Session `expires_at` SHALL 设置为 30 分钟后

#### Scenario: Stripe 未配置时的降级
- **WHEN** `STRIPE_SECRET_KEY` 为空或未配置
- **THEN** 前端 OrderModal SHALL 不显示"在线支付"选项

### Requirement: Payment Success Page
支付成功后用户 SHALL 被重定向到成功页面。

#### Scenario: 支付完成回跳
- **WHEN** 用户在 Stripe 支付页完成支付
- **THEN** Stripe 重定向到 `/payment/success?order_no=xxx`
- **THEN** 页面显示订单号、金额，并轮询订单状态最长 10 秒等待 Webhook 确认

#### Scenario: 支付取消回跳
- **WHEN** 用户在 Stripe 支付页点击取消
- **THEN** Stripe 重定向到 `/payment/cancel?order_no=xxx`
- **THEN** 页面提示"支付已取消"，提供重新支付或返回首页的选项

### Requirement: Order 模型扩展
Order 表 SHALL 新增 Stripe 关联字段。

#### Scenario: 新增字段
- **WHEN** 订单通过 Stripe 支付
- **THEN** `stripe_session_id` 存储 Checkout Session ID
- **THEN** `stripe_payment_intent` 存储 Payment Intent ID（Webhook 回调时填入）


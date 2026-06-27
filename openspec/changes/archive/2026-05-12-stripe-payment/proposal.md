## Why

饭师傅当前仅支持银行转账、现金和兑换码三种支付方式，无法在线即时收款。这是核心营收链路的缺失——用户下完单后需要手动转账再由管理员人工确认，效率低且容易遗漏。接入 Stripe 可实现信用卡/借记卡在线支付、Apple Pay / Google Pay 以及澳洲 PayID（通过 Stripe），自动回调确认支付状态，彻底打通从下单到收款的闭环。

## What Changes

- 后端新增 `stripe` 依赖
- **双模式支付**：同时支持 Stripe Hosted Checkout（跳转）和 Stripe Elements（页面内嵌）
  - Hosted Checkout：后端创建 Checkout Session，前端跳转 Stripe 页面
  - Elements 内嵌：后端创建 PaymentIntent，前端使用 `@stripe/stripe-js` 在 OrderModal 内直接渲染卡号输入 + Payment Request Button（Apple Pay / Google Pay）
- 后端新增 Stripe Webhook 端点，统一处理 `checkout.session.completed` 和 `payment_intent.succeeded` 事件
- Order 表新增 `stripe_session_id` / `stripe_payment_intent` 字段
- 前端 OrderModal 支付步骤：默认展示内嵌支付表单（Elements），同时提供"使用 Stripe 安全页面支付"链接跳转 Checkout
- 前端新增支付成功/取消的回调路由页面（Checkout 跳转模式使用）
- 后端 Settings 新增 `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` / `STRIPE_PUBLISHABLE_KEY` 配置
- 管理后台订单详情显示 Stripe 支付信息

## Capabilities

### New Capabilities
- `stripe-checkout`: Stripe Hosted Checkout Session 创建、跳转和成功回调页面
- `stripe-elements`: Stripe Elements 内嵌支付（PaymentIntent + 前端卡号表单 + Payment Request Button）
- `stripe-webhook`: Stripe Webhook 接收与订单状态自动更新（兼容两种支付模式）

### Modified Capabilities

## Impact

- **后端**: `requirements.txt` 新增 `stripe`；新增 `routers/payment.py`（含 create-session、create-intent、webhook）；修改 `models/order.py` 加字段；修改 `config.py` 加 Stripe 配置
- **前端**: `package.json` 新增 `@stripe/stripe-js`；修改 `OrderModal.vue` 支付步骤（内嵌表单 + 跳转链接）；新增 `/payment/success` 和 `/payment/cancel` 路由页
- **数据库**: `orders` 表新增两个字段（`stripe_session_id`, `stripe_payment_intent`）
- **部署**: Stripe Dashboard 配置 Webhook endpoint URL，`.env` 配置 Stripe 密钥

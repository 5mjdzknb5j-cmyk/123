## 1. 后端基础设施

- [x] 1.1 `requirements.txt` 新增 `stripe>=8.0.0` 依赖
- [x] 1.2 `config.py` 新增 `STRIPE_SECRET_KEY`、`STRIPE_WEBHOOK_SECRET`、`STRIPE_PUBLISHABLE_KEY` 配置项
- [x] 1.3 `models/order.py` 新增 `stripe_session_id` (String 255) 和 `stripe_payment_intent` (String 255) 字段
- [x] 1.4 创建 SQL 迁移脚本 `migrations/003_stripe_fields.sql`，ALTER TABLE orders 加两个字段

## 2. 后端 Checkout Session API

- [x] 2.1 新建 `routers/payment.py`，创建 `POST /api/payment/create-session` 端点：接收 `order_no`，创建 Stripe Checkout Session（含 metadata.order_no），更新 `stripe_session_id`，返回 `checkout_url`
- [x] 2.2 `GET /api/payment/config` 端点：返回 `{stripe_enabled, publishable_key}`

## 3. 后端 PaymentIntent API（Elements 模式）

- [x] 3.1 `routers/payment.py` 新增 `POST /api/payment/create-intent` 端点：接收 `order_no`，创建 PaymentIntent（amount 分为单位, currency=aud, metadata 含 order_no），返回 `{client_secret, payment_intent_id}`
- [x] 3.2 校验逻辑：订单存在、`pay_status=pending`、金额 > 0

## 4. 后端 Stripe Webhook

- [x] 4.1 `routers/payment.py` 新增 `POST /api/payment/webhook` 端点：使用原始 body 验证签名
- [x] 4.2 处理 `checkout.session.completed` 事件：从 metadata 取 order_no，更新 pay_status=paid
- [x] 4.3 处理 `payment_intent.succeeded` 事件：从 metadata 取 order_no，更新 pay_status=paid
- [x] 4.4 幂等逻辑 + 订单不存在时记录日志并返回 200

## 5. 后端集成

- [x] 5.1 `main.py` 注册 `payment.router`
- [x] 5.2 修改 `routers/public.py` 的 `create_order`：当 `pay_method=stripe` 时，`pay_status` 设为 `pending`（与当前行为一致，无需改动）

## 6. 前端 Stripe.js 集成

- [x] 6.1 `package.json` 新增 `@stripe/stripe-js` 依赖
- [x] 6.2 新建 `composables/useStripe.ts`：封装 `loadStripe()`、创建 Elements 实例、Payment Element 挂载、`confirmPayment()` 调用
- [x] 6.3 新建 `api/payment.ts`：封装 `getPaymentConfig()`、`createCheckoutSession()`、`createPaymentIntent()` API 调用

## 7. 前端 OrderModal 改造

- [x] 7.1 步骤3 支付方式新增"在线支付（信用卡/Apple Pay）"选项
- [x] 7.2 选中"在线支付"后展开：Stripe Payment Element（卡号/有效期/CVC + 钱包按钮）
- [x] 7.3 "确认下单"按钮逻辑：创建订单 → createPaymentIntent → stripe.confirmPayment()
- [x] 7.4 支付成功后原地显示成功（step=4），失败显示错误信息
- [x] 7.5 支付区域底部添加"使用 Stripe 安全页面支付 →"链接，走 Checkout 跳转流程

## 8. 前端回调页面（Checkout 跳转模式）

- [x] 8.1 新建 `views/PaymentSuccessView.vue`：显示订单信息，轮询订单状态等待 paid
- [x] 8.2 新建 `views/PaymentCancelView.vue`：显示取消提示和重试选项
- [x] 8.3 `router/index.ts` 注册 `/payment/success` 和 `/payment/cancel` 路由

## 9. 前端条件显示

- [x] 9.1 OrderModal 加载时调用 `GET /api/payment/config`，根据 `stripe_enabled` 决定是否显示在线支付选项

## 10. 管理后台扩展

- [x] 10.1 `OrdersView.vue` 订单详情弹窗显示 `stripe_payment_intent`（如有）
- [x] 10.2 支付状态下拉增加 Stripe 相关标注

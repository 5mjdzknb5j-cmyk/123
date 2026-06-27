## Context

饭师傅是一个澳洲本地中餐订阅配送平台。当前支付方式仅限线下（银行转账/现金/兑换码），管理员需要手动确认支付。后端使用 FastAPI + SQLAlchemy 2.0 async + MySQL，前端使用 Vue 3 + Vite。已有完整的订单创建流程（`OrderModal.vue` → `POST /api/orders`），但 `pay_method` 只有 `transfer`/`cash`/`redeem` 三种。

## Goals / Non-Goals

**Goals:**
- 支持两种在线支付模式，用户可自行选择：
  - **Elements 内嵌模式（默认）**：卡号表单 + Apple Pay / Google Pay 按钮直接渲染在 OrderModal 内
  - **Hosted Checkout 跳转模式**：用户点击链接跳转 Stripe 托管页面
- 两种模式共享同一套 Webhook 处理逻辑
- 支持信用卡/借记卡、Apple Pay、Google Pay（AUD 货币）
- 管理后台可查看 Stripe 交易信息

**Non-Goals:**
- 不做定期扣款/订阅计费（Stripe Subscriptions）
- 不做退款 API（初期通过 Stripe Dashboard 手动退款）
- 不做多货币支持（仅 AUD）
- 不做 Stripe Connect（不涉及分账）

## Decisions

### 1. 双模式并行策略

两种模式在后端对应不同的 API，但共享 Webhook 和 Order 模型扩展：

| | Hosted Checkout | Elements 内嵌 |
|---|---|---|
| 后端 API | `POST /api/payment/create-session` | `POST /api/payment/create-intent` |
| 创建对象 | Checkout Session | PaymentIntent |
| 前端行为 | `window.location.href` 跳转 | `stripe.confirmPayment()` 原地完成 |
| Webhook 事件 | `checkout.session.completed` | `payment_intent.succeeded` |
| Apple/Google Pay | Stripe 页面自带 | Payment Request Button |

### 2. 订单创建与支付分离

流程：
1. 前端提交 `POST /api/orders`，`pay_method=stripe`，后端创建订单（`pay_status=pending`），返回 `order_no`
2. 前端根据用户选择调用：
   - 内嵌模式 → `POST /api/payment/create-intent` → 拿 `client_secret` → `stripe.confirmPayment()`
   - 跳转模式 → `POST /api/payment/create-session` → 拿 `checkout_url` → redirect
3. Webhook 回调 → 更新 `pay_status=paid`

**为什么先建订单再支付**：避免"钱收了没订单"的风险。如果支付完成但 Webhook 延迟，订单至少已存在。

### 3. 前端 UX 设计

OrderModal 步骤3（支付方式）改造：
- 选项列表：`银行转账/PayID` | `现金支付` | `兑换码` | `在线支付`
- 选中"在线支付"后展开支付区域：
  - 上方：Payment Request Button（Apple Pay / Google Pay，浏览器支持时自动显示）
  - 中间：Stripe Card Element（卡号/有效期/CVC 一体化输入框）
  - 下方小字链接："使用 Stripe 安全页面支付 →"（点击走 Checkout 跳转流程）
- 点击"确认下单"后：先创建订单 → 再 `confirmPayment()`
- 支付成功后原地显示成功状态（step=4）

### 4. Webhook 统一处理

单一 Webhook 端点 `POST /api/payment/webhook` 处理两种事件：
- `checkout.session.completed` → 从 `session.metadata.order_no` 取订单号
- `payment_intent.succeeded` → 从 `payment_intent.metadata.order_no` 取订单号
- 统一更新 `pay_status=paid` + 写入 `stripe_payment_intent`

幂等：通过 `pay_status` 状态检查避免重复处理。

### 5. 前端 Stripe.js 集成

使用 `@stripe/stripe-js` (ESM)：
- `loadStripe(publishableKey)` 初始化
- `elements.create('payment')` 创建 Payment Element（新版统一组件，自动包含卡号和钱包支付）
- 比旧版 Card Element 更现代，自带 Apple Pay / Google Pay 集成

### 6. Publishable Key 传递

前端需要 `STRIPE_PUBLISHABLE_KEY` 初始化 Stripe.js。通过 `GET /api/payment/config` 端点返回（公钥本身不敏感），同时返回 `stripe_enabled` 标志。

## Risks / Trade-offs

- **[风险] Webhook 重复/乱序** → 幂等检查，只处理 `pay_status != 'paid'` 的订单
- **[风险] 用户支付成功但 Webhook 延迟（内嵌模式）** → `confirmPayment()` 成功即可视为支付完成，前端直接展示成功；Webhook 作为最终一致性保障
- **[风险] Payment Element 浏览器兼容性** → Payment Element 支持所有现代浏览器；极端情况用户可走 Checkout 跳转
- **[取舍] 两种模式增加维护成本** → 代码量增加约 30%，但用户体验显著提升；Webhook 逻辑共享降低复杂度
- **[取舍] 不用旧版 Card Element** → Payment Element 是 Stripe 推荐的新方案，自动适配更多支付方式

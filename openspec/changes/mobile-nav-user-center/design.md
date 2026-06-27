## Context

当前 `App.vue` 仅渲染 `<router-view />`。移动端 (<768px) 时 `CapsuleNav.vue` 隐藏了导航链接，只保留品牌 logo 和登录/订阅按钮。用户中心包含 `MyOrdersView.vue` (订单列表+暂停+改地址) 和 `MyProfileView.vue` (个人资料+地址管理+放餐照片)。

## Goals / Non-Goals

**Goals:**
- 移动端有固定底部 tab 导航
- 用户中心功能完善 (月卡、权益)
- 推荐码与兑换码分离，独立追踪

**Non-Goals:**
- 不改变桌面端导航逻辑 (底部 tab 仅在移动端显示)
- 不实现自动发放推荐奖励 (第一版人工审核后通过兑换码发放)
- 不做月卡自动续费

## Decisions

### 1. 底部导航实现方式

**选择**: 在 `App.vue` 中添加 `MobileTabBar.vue`，通过 CSS media query (`max-width: 768px`) 控制显示/隐藏。Tab 使用 `<router-link>` 导航。

Tab 映射:
- 首页 → `/` (home)
- 菜单 → `/#menu` (scroll to menu section)
- 预约 → 打开 OrderModal (emit event)
- 客服 → 打开联系方式弹窗 (微信/WhatsApp/小红书选择)
- 我的 → `/my/orders` (需登录)

"预约" tab 使用特殊样式 (略大/突出)。

### 2. 推荐码系统

**选择**: 新建两张表:
- `referral_codes`: user_id (unique), code (unique, 6位字母数字), created_at
- `referral_records`: id, referrer_user_id, referee_order_no, referee_name, status, reward_amount, created_at

推荐码在用户注册后自动生成。下单时有可选的"推荐码"输入 (与兑换码输入框分开)。后台可查看推荐统计。

### 3. 月卡展示逻辑

**选择**: 不新建"月卡"表，从已有订单数据推导: 查询用户的月卡订单 (plan_code="monthly")，计算已用周数、剩余周数、暂停周数。前端 `MyMonthlyCardView.vue` 展示卡片式状态。

**理由**: 避免引入新的计费实体，复用 Order 模型。月卡本质是 4 周额度，每周是一个 cycle 的订单。

## Risks / Trade-offs

- **[权衡] 推荐奖励人工发放 → 第一版简单可控，后期可自动化
- **[风险] 底部导航遮挡页面底部内容 → 添加 `padding-bottom` 到主内容区域
- **[权衡] 月卡状态从订单推导可能不够精确 → 可接受，后期可引入专用月卡实体

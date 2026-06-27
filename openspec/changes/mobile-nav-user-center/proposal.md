## Why

当前移动端没有底部导航栏，768px 以下导航链接直接隐藏，用户只能通过顶部胶囊导航访问有限功能。用户中心只有基础的订单列表和地址管理。方案要求添加 5 个 tab 的移动端底部导航 (首页/菜单/预约/客服/我的)，并将用户中心扩展为"我的饭师傅"，包含月卡管理、权益中心 (兑换码、推荐奖励、补偿抵扣) 等功能。同时需要建立独立于兑换码的推荐码追踪系统。

## What Changes

- **移动端底部导航栏**: 新增 `MobileTabBar.vue`，5 个 tab (首页/菜单/预约/客服/我的)，预约按钮略突出显示，客服 tab 直接打开联系方式选择
- **用户中心重命名**: 从通用"我的"改为"我的饭师傅"
- **用户中心扩展**: 我的饭师傅包含当前订单、我的月卡 (剩余额度、已用/暂停周数)、我的权益 (兑换码、推荐奖励、补偿抵扣、抵扣券)、我的地址、联系客服
- **推荐码系统**: 新建推荐码表，每个用户有唯一推荐码，被推荐人下单时记录来源，后台可查看推荐统计
- **权益中心页面**: 新增 `MyBenefitsView.vue`，展示用户可用兑换码、推荐奖励额度、补偿抵扣余额

## Capabilities

### New Capabilities
- `mobile-tab-bar`: 移动端底部 5-tab 导航栏
- `user-center-expansion`: 我的饭师傅用户中心扩展 (月卡、权益)
- `referral-system`: 推荐码追踪系统

### Modified Capabilities

## Impact

- **前端**: 新增 `MobileTabBar.vue`, `MyBenefitsView.vue`, `MyMonthlyCardView.vue`；修改 `App.vue`, `router/index.ts`, `MyOrdersView.vue`, `MyProfileView.vue`
- **后端**: 新增 `models/referral.py` (推荐码表)；`routers/auth.py` 新增推荐码和权益端点
- **数据库**: 新增 `referral_codes` 表和 `referral_records` 表

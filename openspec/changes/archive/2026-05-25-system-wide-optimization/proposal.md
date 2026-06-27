## Why

上线卡登录功能后，系统进入稳定运营阶段，但前台缺失关键入口（联系/查单）、下单表单冗余字段拖累转化、后台管理面板大量功能残缺（套餐不可编辑、周期手填易错、配送单缺图片、菜品库无批量导入、内容管理未更新）、首页菜单切换缺失且移动端适配不佳。需要一轮系统级优化以提升用户体验和运营效率。

## What Changes

### 前台体验
- 导航栏增加"联系我们"（微信一键复制 + WhatsApp 跳转）和"查询订单"入口
- 首页菜单区域改为"本周/下周"双 Tab，默认显示下周菜单，用户可自由切换
- 修复首页呼吸灯/reveal 动画失效问题
- 内容管理后台 → 前台展示全链路打通（当前 ContentView 分组与前台组件脱节）
- 移动端整体适配优化（导航、菜单 Tab、卡片布局）
- 订单状态页（OrderLookupView）完善，支持订单进度时间线展示

### 下单流程
- 去掉邮箱字段（登录后从用户信息自动带入）
- 去掉单元号字段（合并到地址搜索或备注）
- 微信昵称改为必填（配送员联系需要）
- 登录用户自动回填姓名、手机号、地址等已保存信息
- 下单成功后保存用户信息，供下次复用

### 个人中心
- MyProfileView 增加完整的个人信息 CRUD（姓名、手机、邮箱、微信、默认地址、默认备注、放置照片）
- 地址管理已有，确保与下单流程联动

### 后台系统
- **套餐管理**：支持编辑套餐名称、价格、描述等核心字段（当前 PlansView 只有上/下架开关）
- **周期管理**：日期选择改为日历组件，避免手动输入格式错误
- **配送清单**：修复导出功能，支持显示/导出下单时用户上传的放置位置图片
- **菜品库**：支持"删除全部"和"一键导入"（批量 CSV/JSON）
- **菜单管理**：支持从菜品库快速组建本周/下周菜单
- **内容管理**：更新分组和 key 以匹配当前前台组件结构

### 冗余接口清理
- 移除前端未调用的后端接口：`/api/auth/referral`、`/api/auth/benefits`、`/api/auth/monthly-card`、`/api/admin/drivers/*`、`/api/admin/referrals/*`、`/api/admin/sms-config/*`（前端有但功能未启用可保留标记）、`/api/driver/*` 全部、`/api/upload`、`/api/payment/create-session`（仅用 embedded 支付）
- `MobileTabBar.vue`、`HowSteps.vue`、`ScrollProgress.vue`、`RedeemSection.vue`、`FssSafetySection.vue`、`MenuShareGenerator.vue` — 已废弃的前端组件标记清理

## Capabilities

### New Capabilities
- `nav-contact-order-lookup`: 导航栏增加"联系我们"下拉（微信复制 + WhatsApp）和"查询订单"入口，OrderLookupView 时间线增强
- `order-form-streamline`: 下单表单精简（去邮箱/单元号，微信必填，登录回填，下单后保存）
- `admin-plan-edit`: 后台套餐完整编辑功能（名称、价格、描述、餐数配置等）
- `admin-cycle-calendar`: 后台周期管理改用日历选择器
- `admin-delivery-images`: 配送清单展示/导出用户上传的放置位置图片
- `admin-dish-batch`: 菜品库批量删除 + 一键 CSV/JSON 导入
- `menu-week-tabs`: 首页菜单双 Tab（本周/下周），默认下周，支持切换
- `admin-content-sync`: 内容管理分组与前台组件对齐，确保编辑即所见
- `profile-crud`: 个人中心完整信息编辑（含微信字段）
- `mobile-responsive-fix`: 移动端整体适配修复（导航、菜单、卡片、动画）
- `dead-code-cleanup`: 清理冗余后端接口和废弃前端组件

### Modified Capabilities
_无现有 spec 需要修改_

## Impact

- **前端**：`CapsuleNav.vue`、`OrderModal.vue`、`MenuTabs.vue`、`HomeView.vue`、`MyProfileView.vue`、`OrderLookupView.vue`，以及废弃组件删除
- **后端**：`routers/admin.py`（套餐编辑、周期日历、配送图片导出、菜品批量）、`routers/public.py`（菜单 API 优化）、`routers/auth.py`（用户信息微信字段）、冗余路由删除
- **数据库**：User 表增加 `wechat` 字段；可能需要 migration
- **后台 UI**：`PlansView.vue`、`CyclesView.vue`、`DeliveryView.vue`、`DishLibraryView.vue`、`MenusView.vue`、`ContentView.vue` 全部需要改造
- **依赖**：无新增外部依赖

## 1. 数据库 & 后端模型

- [x] 1.1 User 表增加 wechat VARCHAR(50) 字段（DDL + Model + _user_dict）
- [x] 1.2 PUT /api/auth/me 和 GET /api/auth/me 支持 wechat 字段读写
- [x] 1.3 POST /api/orders 成功后自动更新用户 profile（name/phone/wechat/suburb/address/default_note）

## 2. 导航栏 — 联系我们 & 查询订单

- [x] 2.1 CapsuleNav 增加"联系我们"dropdown（微信复制 + WhatsApp 跳转）
- [x] 2.2 CapsuleNav 增加"查询订单"导航链接，跳转 /order-lookup
- [x] 2.3 移动端 mobile-menu 同步增加联系我们和查询订单入口
- [x] 2.4 OrderLookupView 增加订单状态时间线展示

## 3. 下单流程精简

- [x] 3.1 OrderModal Step 2 去掉 email 字段
- [x] 3.2 OrderModal Step 2 去掉 unit_number 字段
- [x] 3.3 OrderModal Step 2 wechat 字段改为必填，加验证
- [x] 3.4 OrderModal onMounted 登录用户自动回填（name/phone/wechat/address/note）
- [x] 3.5 Step 3 确认页同步去除 email 展示，增加微信展示

## 4. 个人中心完善

- [x] 4.1 MyProfileView 增加微信字段编辑
- [x] 4.2 MyProfileView 确保地址管理 CRUD 完整联动
- [x] 4.3 MyProfileView 移动端适配

## 5. 菜单 Tab — 默认下周

- [x] 5.1 MenuTabs onMounted 默认选中下周 Tab（无数据 fallback 本周）
- [x] 5.2 无菜单数据时显示空状态 "菜单正在准备中，敬请期待"

## 6. 后台 — 套餐编辑

- [x] 6.1 PlansView 增加编辑 dialog（name/price/original_price/per_meal_price/description/weeks/days_per_week/dishes_per_day/rice_per_day）
- [x] 6.2 PlansView 内联管理套餐特色（增删改 plan-features）

## 7. 后台 — 周期日历

- [x] 7.1 CyclesView week_start/start_date/end_date 改用 el-date-picker
- [x] 7.2 CyclesView plan_code 改用 dropdown（weekly/monthly）
- [x] 7.3 增加日期范围校验（end_date ≥ start_date）

## 8. 后台 — 配送清单图片

- [x] 8.1 DeliveryView 表格增加 placement_image 缩略图列
- [x] 8.2 点击缩略图弹出大图 lightbox
- [x] 8.3 导出 CSV 包含 placement_image URL 列
- [x] 8.4 打印/PDF 导出内嵌图片

## 9. 后台 — 菜品库批量操作

- [x] 9.1 后端新增 DELETE /api/admin/dishes/batch 接口（按分类批量删除）
- [x] 9.2 后端新增 POST /api/admin/dishes/import 接口（JSON 数组导入）
- [x] 9.3 DishLibraryView 增加"删除全部"按钮 + 二次确认
- [x] 9.4 DishLibraryView 增加"一键导入"功能（支持 JSON 粘贴和 CSV 上传）

## 10. 后台 — 内容管理同步

- [x] 10.1 ContentView GROUPS 增加 faq/menu/values 分组
- [x] 10.2 KEY_LABELS 补全前台实际使用的所有 content key
- [x] 10.3 未知 key 自动展示原始 key 名可编辑

## 11. 移动端适配修复

- [x] 11.1 CapsuleNav 移动端菜单完整功能验证
- [x] 11.2 MenuTabs 移动端 Tab 横向滚动
- [x] 11.3 PlanCard 移动端单列全宽布局验证
- [x] 11.4 Reveal 动画移动端 IntersectionObserver 触发验证与修复
- [x] 11.5 HomeView 整体移动端走查修复

## 12. 冗余代码清理

- [x] 12.1 后端删除未使用路由：auth/referral, auth/benefits, auth/monthly-card
- [x] 12.2 后端删除 driver router 全部路由（保留空壳 + future-use 注释）
- [x] 12.3 后端 upload router（保留，ImageUploader 仍在使用）
- [x] 12.4 后端 payment/create-session（保留，OrderModal fallback 仍引用）
- [x] 12.5 后端删除 admin/referrals/* 路由（admin/drivers 保留，DeliveryView 引用）
- [x] 12.6 前端删除废弃组件：MobileTabBar, HowSteps, ScrollProgress, RedeemSection, FssSafetySection, MenuShareGenerator
- [x] 12.7 清理 router 中对已删除组件/视图的引用
- [x] 12.8 Driver 视图文件顶部添加 future-use 注释标记
- [x] 12.9 验证 build 成功，无 import 错误

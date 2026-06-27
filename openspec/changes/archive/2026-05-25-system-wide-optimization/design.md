## Context

饭师傅小饭桌是一个中式家常饭订阅平台（Vue 3 + FastAPI + MySQL），已完成 Apple 风格 UI 重构、3 步下单流程、Stripe 内嵌支付和登录卡控。当前问题：

- **前台**：导航缺少联系/查单入口，菜单 Tab 逻辑存在但默认未显示下周，reveal 动画偶发失效，移动端适配不完善
- **下单**：仍收集邮箱、单元号等冗余字段，微信昵称未设必填，登录用户未自动回填已有信息
- **后台**：PlansView 仅有上下架开关无法编辑，CyclesView 手填日期易错，DeliveryView 缺放置图片展示/导出，DishLibraryView 无批量操作，ContentView 分组与前台脱节
- **代码卫生**：约 15 个后端路由前端从未调用，6 个废弃组件仍在代码库

## Goals / Non-Goals

**Goals:**
- 前台补齐联系我们、查询订单两个核心入口
- 下单表单字段精简到最少必要项，登录用户自动回填，下单后保存
- 后台 6 大管理模块全部可用、可编辑
- 菜单双 Tab（本周/下周）默认展示下周
- 移动端核心页面适配合格
- 清理死代码和冗余接口

**Non-Goals:**
- 不做新功能（社交分享、优惠券系统、司机端 App）
- 不改变技术栈或部署架构
- 不做数据迁移（仅 schema 增量变更）
- 不重构已稳定的支付流程和登录系统

## Decisions

### D1: User 表增加 wechat 字段

`ALTER TABLE users ADD COLUMN wechat VARCHAR(50) DEFAULT NULL;`

理由：微信昵称要设为下单必填，需要在 User 模型持久化。通过 Alembic/手动 DDL 增量添加，不影响存量数据。

替代方案：存到 JSON 扩展字段 → 查询不便，且下单后要回填，SQL 列更直接。

### D2: 下单表单精简策略

| 字段 | 动作 | 理由 |
|------|------|------|
| email | 去掉 | 登录时已获取，后端从 user token 取 |
| unit_number | 去掉 | 合并到 delivery_note 或 address 字段 |
| wechat | **必填** | 配送员联系首选渠道 |
| customer_name, phone, address | 登录用户自动回填 | 从 userStore.userInfo 取值 |

下单成功后端自动更新 User 的 name/phone/wechat/default_note/suburb/address。

### D3: 导航栏改造 — 下拉而非新页面

"联系我们" → CapsuleNav 内 dropdown（微信号复制 + WhatsApp 链接）
"查询订单" → 跳转 `/order-lookup` 已有页面

理由：不增加页面复杂度，利用已有 `useContactActions` composable 和 `OrderLookupView`。

### D4: 菜单 Tab 默认下周

MenuTabs 已有 `thisWeekStart` / `nextWeekStart` 计算逻辑，只需在 `onMounted` 中将 `activeIdx` 设为下周所在 index。若下周无数据则 fallback 到最近有数据的周。

### D5: 后台套餐编辑 — 扩展现有 PlansView

在 PlansView 中增加 inline 编辑或 dialog 表单，调用已有 `PATCH /api/admin/plans/:id`（后端已支持任意字段更新）。

### D6: 后台周期日历 — Element Plus DatePicker

CyclesView 的 week_start/start_date/end_date 字段替换为 `el-date-picker`，提交时格式化为 `YYYY-MM-DD`。

### D7: 配送清单图片 — 利用已有 placement_image

Order 表已有 `placement_image` 字段（存 URL），DeliveryView 在表格中增加缩略图列，导出时嵌入图片 URL 或附表。

### D8: 菜品库批量操作

- "删除全部"：`DELETE /api/admin/dishes/batch` 新增端点，前端确认弹窗
- "一键导入"：`POST /api/admin/dishes/import` 接受 JSON array（`[{name, category, spice_level, flavor_tags}]`），前端支持粘贴 CSV 或上传 JSON

### D9: 内容管理同步

对比前台组件实际引用的 content key 与 ContentView 的 `GROUPS`/`KEY_LABELS`，增补缺失的 key（如 FAQ、菜单区域标题等），删除废弃的 key。

### D10: 冗余代码清理策略

分两步：
1. 后端：对比前端 API 调用列表，标记未使用路由，添加 `@deprecated` 注释后统一删除
2. 前端：删除 `MobileTabBar.vue`、`HowSteps.vue`、`ScrollProgress.vue`、`RedeemSection.vue`、`FssSafetySection.vue`、`MenuShareGenerator.vue`

不删除 driver 相关视图（`DriverLoginView`、`DriverTasksView`），但标记为 future-use。

## Risks / Trade-offs

- **User.wechat DDL** → 低风险，nullable 列不影响存量。线上执行 `ALTER TABLE` 时表锁短暂（< 1s for small table）
- **去掉 email/unit_number 字段** → 已下单数据不受影响（Order 表仍保留），仅影响未来新订单。若部分用户习惯填单元号，需在提示文案中引导写到备注
- **批量删除菜品** → 增加二次确认弹窗，且不级联删除已关联的菜单记录
- **冗余接口删除** → 确保 grep 全量扫描前端所有文件，避免遗漏动态拼接的 URL

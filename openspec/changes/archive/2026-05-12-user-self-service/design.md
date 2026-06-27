## Context

用户认证系统已实现，用户可通过 SMS/Email/Google/Apple 登录。前端已有 `MyOrdersView.vue`（订单历史）和 `MyProfileView.vue`（个人资料编辑）。但用户无法自助管理地址、暂停配送或设置忌口备注。当前 `User` 表只有一个 `address` + `suburb` + `default_note` 字段。

## Goals / Non-Goals

**Goals:**
- 用户可以管理多个配送地址（增删改、设默认）
- 用户可以申请暂停配送（指定暂停日期范围）
- 用户可以修改未配送订单的地址
- 用户可以管理忌口/过敏备注，下单时自动填充

**Non-Goals:**
- 不做订阅套餐切换（需重新下单）
- 不做退款申请（通过联系客服或 Stripe Dashboard）
- 不做地址自动补全（Google Places API，后续可加）

## Decisions

### 1. 多地址模型
新建 `user_addresses` 表：`id`, `user_id`, `label`(如"家"/"公司"), `suburb`, `address`, `is_default`, `created_at`。下单时用户可选择已有地址或新输入。User 表原有的 `suburb`/`address` 保留作为兼容字段。

### 2. 暂停配送
Order 表新增 `pause_from` / `pause_to` (DATE 类型)。暂停期间配送清单自动排除该订单。暂停只对进行中（`submitted`/`confirmed`）的订单生效。前端 MyOrdersView 显示暂停/恢复按钮。

### 3. 修改地址
仅允许修改 `status` 为 `submitted` 或 `confirmed` 的订单地址（未开始配送）。`delivering`/`completed`/`cancelled` 状态不可修改。

### 4. 忌口备注
使用 `User.default_note` 字段存储，前端在 MyProfileView 提供文本域编辑。OrderModal 下单时如果用户已登录，自动将 `default_note` 填充到 `delivery_note`。

## Risks / Trade-offs

- **[风险] 暂停期配送清单遗漏** → 修改 `delivery_list` 查询逻辑，排除暂停期订单
- **[取舍] 单表存储地址** → 简单直接，后续如需地址共享或历史追溯可拆分
- **[取舍] 暂停仅支持一个时间段** → 如需多次暂停可扩展为 `order_pauses` 关联表

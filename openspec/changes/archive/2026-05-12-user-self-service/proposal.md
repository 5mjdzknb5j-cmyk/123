## Why

目前用户登录后只能查看订单历史和修改基本资料，但无法对已有订单进行自助管理。用户需要暂停/顺延订阅、修改配送地址、管理忌口/过敏备注等操作，目前只能通过联系客服完成。提供自助功能可以大幅降低客服压力，提升用户体验。

## What Changes

- 用户个人中心增加"我的地址"管理（多地址支持，设置默认地址）
- 用户可以对进行中的订单申请"暂停配送"（指定暂停日期范围）
- 用户可以修改订单的配送地址（仅限未配送的订单）
- 用户可以管理忌口/过敏备注，下单时自动填充
- 后端新增对应的 API 端点
- 前端 `MyProfileView.vue` 和 `MyOrdersView.vue` 扩展功能

## Capabilities

### New Capabilities
- `user-address-management`: 用户多地址管理（增删改、设默认）
- `order-pause-resume`: 订阅暂停/顺延功能
- `order-address-change`: 用户修改未配送订单的配送地址
- `dietary-notes`: 忌口/过敏备注管理与自动填充

### Modified Capabilities

## Impact

- **后端**: 新增 `models/user_address.py`；`routers/auth.py` 新增地址管理、订单暂停、地址修改、备注管理端点
- **前端**: 扩展 `MyProfileView.vue`（地址管理+备注管理）、`MyOrdersView.vue`（暂停/改地址操作）
- **数据库**: 新建 `user_addresses` 表；`orders` 表可能新增 `pause_from` / `pause_to` 字段
- **API**: 新增 6-8 个用户端点

# order-date-filter Specification

## Purpose
TBD - created by archiving change admin-date-filter. Update Purpose after archive.
## Requirements
### Requirement: 后端日期范围过滤
`GET /api/admin/orders` SHALL 支持 `date_from` 和 `date_to` 查询参数进行日期范围过滤。

#### Scenario: 同时提供 date_from 和 date_to
- **WHEN** 请求 `GET /api/admin/orders?date_from=2026-05-01&date_to=2026-05-10`
- **THEN** 返回 `created_at` 在 2026-05-01 00:00:00 到 2026-05-10 23:59:59 之间的订单

#### Scenario: 仅提供 date_from
- **WHEN** 请求 `GET /api/admin/orders?date_from=2026-05-01`
- **THEN** 返回 `created_at` >= 2026-05-01 00:00:00 的所有订单

#### Scenario: 仅提供 date_to
- **WHEN** 请求 `GET /api/admin/orders?date_to=2026-05-10`
- **THEN** 返回 `created_at` <= 2026-05-10 23:59:59 的所有订单

#### Scenario: 不提供日期参数
- **WHEN** 请求 `GET /api/admin/orders` 不带日期参数
- **THEN** 行为与当前一致，返回所有订单（不过滤日期）

#### Scenario: 日期与其他筛选条件组合
- **WHEN** 同时提供 `date_from`、`status`、`search` 参数
- **THEN** 所有条件 AND 组合过滤

### Requirement: 前端日期选择器
`OrdersView.vue` SHALL 在筛选栏显示日期范围选择器。

#### Scenario: 选择日期范围
- **WHEN** 管理员在日期选择器中选择起止日期
- **THEN** 自动触发 `fetchOrders` 并传递 `date_from` 和 `date_to` 参数

#### Scenario: 清除日期筛选
- **WHEN** 管理员清除日期选择器
- **THEN** 移除日期参数并重新查询全部订单


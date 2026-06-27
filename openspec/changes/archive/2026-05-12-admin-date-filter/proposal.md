## Why

后台订单管理列表目前只支持按状态和关键词搜索，无法按日期范围筛选。随着订单量增长，管理员需要快速定位特定时间段的订单用于对账、统计和运营分析。这是运营基础需求。

## What Changes

- 后端 `list_orders` 接口新增 `date_from` 和 `date_to` 可选查询参数，基于 `Order.created_at` 进行范围过滤
- 前端 `OrdersView.vue` 筛选栏新增 `el-date-picker` 日期范围选择器
- 前端 admin API 客户端传递日期参数

## Capabilities

### New Capabilities
- `order-date-filter`: 后台订单列表的日期范围筛选

### Modified Capabilities

## Impact

- **后端**: 修改 `routers/admin.py` 的 `list_orders` 函数签名和查询逻辑
- **前端**: 修改 `views/admin/OrdersView.vue` 模板和 `fetchOrders` 函数；修改 `api/admin.ts` 传参
- **数据库**: 无变更（`created_at` 已有索引或可加索引）

## Context

后台订单管理 `GET /api/admin/orders` 当前支持 `status`、`plan`、`search` 三个筛选参数，缺少日期范围。前端 `OrdersView.vue` 使用 Element Plus 组件库，具备 `el-date-picker` 范围选择器。

## Goals / Non-Goals

**Goals:**
- 后端 `list_orders` 接口支持 `date_from` 和 `date_to` 参数
- 前端筛选栏新增日期范围选择器
- 日期基于 `Order.created_at` 字段过滤

**Non-Goals:**
- 不做按 `cycle_start` / `cycle_end` 的筛选（可后续扩展）
- 不做日期快捷选项（近7天/近30天等，Element Plus 自带可后加）

## Decisions

### 1. 日期字段选择
基于 `created_at`（下单时间）过滤，这是管理员最常用的对账维度。`cycle_start` 适合配送视图，此处不涉及。

### 2. 参数格式
`date_from` 和 `date_to` 使用 `YYYY-MM-DD` 字符串格式。后端将 `date_from` 转为当天 00:00:00，`date_to` 转为当天 23:59:59，确保包含边界日期的全部订单。

### 3. 前端组件
使用 `el-date-picker type="daterange"` 组件，值绑定为 `[startDate, endDate]` 数组，change 事件触发重新查询。

## Risks / Trade-offs

- **[风险] 大量数据查询慢** → `created_at` 已有隐式时间排序（自增 ID），如有性能问题可加索引
- **[取舍] 只筛选 created_at** → 简单实用，后续需求再扩展

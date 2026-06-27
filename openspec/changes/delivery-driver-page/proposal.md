## Why

当前只有管理员后台的配送清单 (`GET /api/admin/delivery`)，没有面向配送员的独立页面。配送员需要在移动端查看今日任务列表，每一站的客户信息、地址、配送备注、放餐照片，并能更新配送状态。同时后台缺少路线分组 (A/B/C) 和配送员分配功能，无法高效管理多条配送路线。

## What Changes

- **新增配送员端页面**: 独立的移动端优先页面，配送员通过简单登录 (手机号+密码) 查看今日配送任务
- **卡片式任务列表**: 每张卡片显示第几站、客户姓名、电话(可拨打)、地址、配送备注、放餐照片(可点击放大)、今日菜品、状态按钮(待配送/已送达)
- **后台路线分组**: 支持路线 A/B/C 分组，管理员可将订单分配到不同路线
- **配送员管理**: 后台可添加配送员账户，将路线分配给配送员
- **顺序编号**: 每条路线内的站点自动编号
- **Zeo 导出优化**: 导出表使用系统解析后的完整结构化地址

## Capabilities

### New Capabilities
- `driver-page`: 配送员端移动页面 (任务列表、状态更新、照片查看)
- `route-management`: 后台路线 A/B/C 分组与配送员分配
- `zeo-export`: Zeo 路线规划导出优化

### Modified Capabilities

## Impact

- **后端**: 新增 `models/driver.py` (配送员模型)、`routers/driver.py` (配送员 API)；修改 `models/order.py` (新增 route_group, stop_order 字段)；修改 `admin.py` (路线管理端点)
- **前端**: 新增 `DriverView.vue` (配送员页面)；admin 新增 `DriversView.vue`, `RoutesView.vue`
- **数据库**: 新增 `drivers` 表；orders 新增 `route_group`, `stop_order`, `assigned_driver_id` 字段
- **路由**: 新增 `/driver` 前端路由

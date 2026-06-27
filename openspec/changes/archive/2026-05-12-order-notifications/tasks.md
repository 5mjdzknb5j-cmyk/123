## 1. 后端通知服务

- [x] 1.1 新建 `services/notification.py`，实现 `notify_order_created(order, db)` 函数：发送用户确认 SMS/Email + 管理员 Email 提醒
- [x] 1.2 实现 `notify_order_status_changed(order, new_status, db)` 函数：根据状态发送对应通知
- [x] 1.3 通知模板：定义 SMS 模板（短文本）和 Email 模板（HTML）
- [x] 1.4 `config.py` 新增 `ADMIN_NOTIFY_EMAIL` 配置项

## 2. 后端集成

- [x] 2.1 修改 `routers/public.py` 的 `create_order`：订单创建成功后 `asyncio.create_task(notify_order_created(...))`
- [x] 2.2 修改 `routers/admin.py` 的 `update_order`：当 `status` 字段变更时 `asyncio.create_task(notify_order_status_changed(...))`
- [x] 2.3 新建 `services/__init__.py` 模块

## 3. 辅助

- [x] 3.1 通知函数内部查找用户的 email（通过 `Order.phone` 关联 `User.email`）
- [x] 3.2 确保 DryRun 模式下通知只写日志不实际发送

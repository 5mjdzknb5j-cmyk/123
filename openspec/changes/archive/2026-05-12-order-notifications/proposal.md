## Why

用户下单后没有任何确认通知，只能靠记住订单号手动查询。管理员也无法在新订单到来时第一时间得知。缺少通知会导致用户焦虑、客服压力大、配送延误。需要在关键节点自动发送 SMS / Email 通知。

## What Changes

- 后端新建通知服务模块，复用已有的 SMS provider 和 Email provider 基础设施
- 下单成功后自动发送确认通知（SMS + Email，取决于用户联系方式）
- 订单状态变更时发送通知（confirmed / delivering / completed）
- 新订单到来时向管理员发送提醒（Email）
- 通知模板可配置（通过 `sms_config` 表或 `site_content` 扩展）
- 后台管理新增通知日志查看

## Capabilities

### New Capabilities
- `order-confirmation-notify`: 下单成功后自动通知用户
- `order-status-notify`: 订单状态变更自动通知用户
- `admin-new-order-alert`: 新订单管理员提醒

### Modified Capabilities

## Impact

- **后端**: 新增 `services/notification.py`；修改 `routers/public.py` 的 `create_order` 和 `routers/admin.py` 的 `update_order` 触发通知
- **前端**: 后台管理可选新增通知记录页面
- **依赖**: 复用已有 `sms/__init__.py` 和 `email.py`，无需新增外部依赖
- **配置**: `config.py` 新增 `ADMIN_NOTIFY_EMAIL` 管理员通知邮箱

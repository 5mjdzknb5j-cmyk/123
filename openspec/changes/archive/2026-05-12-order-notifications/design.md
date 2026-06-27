## Context

项目已有完整的 SMS 多平台发送基础设施（`sms/` 模块，支持 Twilio/阿里云/腾讯云/DryRun）和 Email 发送能力（`email.py` 通过 SMTP），这些在用户认证系统中已实现。现在需要在订单生命周期的关键节点复用这些基础设施发送通知。

## Goals / Non-Goals

**Goals:**
- 下单成功后自动发送确认通知（SMS + Email）
- 订单状态变更时通知用户（确认/配送中/完成）
- 管理员收到新订单提醒（Email）
- 通知发送异步执行，不阻塞主流程
- 通知失败不影响订单操作

**Non-Goals:**
- 不做微信通知（需公众号/小程序，后续独立 change）
- 不做通知模板的后台编辑 UI（初期硬编码模板，后续可配置化）
- 不做推送通知（Push Notification）
- 不做每日配送提醒定时任务（后续独立 change）

## Decisions

### 1. 通知服务架构
新建 `services/notification.py` 作为统一入口，内部调用 `sms/__init__.py` 和 `email.py`。通知发送使用 `asyncio.create_task()` 异步执行，不阻塞 API 响应。

### 2. 通知触发点
- `POST /api/orders`（create_order）→ 触发用户订单确认 + 管理员新订单提醒
- `PATCH /api/admin/orders/{id}`（update_order）→ 状态变更时触发用户通知
- 触发逻辑写在 router 层，调用 notification service

### 3. 通知渠道选择
- 有手机号 → 发 SMS
- 有邮箱 → 发 Email
- 管理员提醒 → 仅 Email（通过 `ADMIN_NOTIFY_EMAIL` 配置）
- 两者都有则同时发送

### 4. 失败处理
通知发送失败仅记录日志（`logger.error`），不重试，不影响主流程。后续可加重试队列。

## Risks / Trade-offs

- **[风险] SMS 发送费用** → 状态通知频次低（每订单 3-4 条），费用可控
- **[风险] 异步任务丢失** → 使用 `asyncio.create_task` 不保证持久化，服务重启会丢；初期可接受，后续用任务队列
- **[取舍] 硬编码模板** → 开发速度快，但修改需要改代码部署；后续可迁移到 `site_content` 配置

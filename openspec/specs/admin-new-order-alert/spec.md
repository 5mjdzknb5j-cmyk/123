# admin-new-order-alert Specification

## Purpose
TBD - created by archiving change order-notifications. Update Purpose after archive.
## Requirements
### Requirement: 管理员新订单提醒
新订单创建时系统 SHALL 向管理员发送 Email 提醒。

#### Scenario: 发送管理员提醒
- **WHEN** 新订单创建成功
- **THEN** 系统向 `ADMIN_NOTIFY_EMAIL` 配置的邮箱发送提醒
- **THEN** 邮件内容包含：订单号、客户姓名、套餐、金额、区域

#### Scenario: 管理员邮箱未配置
- **WHEN** `ADMIN_NOTIFY_EMAIL` 为空
- **THEN** 跳过管理员提醒，不报错

#### Scenario: 异步发送
- **WHEN** 新订单创建
- **THEN** 管理员提醒 SHALL 异步发送，不阻塞订单创建响应


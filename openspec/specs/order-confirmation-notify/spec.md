# order-confirmation-notify Specification

## Purpose
TBD - created by archiving change order-notifications. Update Purpose after archive.
## Requirements
### Requirement: 下单成功发送确认通知
用户下单成功后系统 SHALL 自动发送订单确认通知。

#### Scenario: 用户有手机号
- **WHEN** 订单创建成功且用户有有效手机号
- **THEN** 系统通过 SMS 发送确认通知，内容包含订单号、套餐名称、金额、配送日期

#### Scenario: 用户有邮箱
- **WHEN** 订单创建成功且关联用户有邮箱
- **THEN** 系统通过 Email 发送确认通知，内容包含订单详情

#### Scenario: 通知发送失败
- **WHEN** SMS 或 Email 发送失败
- **THEN** 系统记录错误日志，但不影响订单创建成功的响应

#### Scenario: 异步发送
- **WHEN** 订单创建成功
- **THEN** 通知 SHALL 异步发送，不阻塞 `POST /api/orders` 的响应时间


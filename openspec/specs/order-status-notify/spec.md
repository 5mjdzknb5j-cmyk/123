# order-status-notify Specification

## Purpose
TBD - created by archiving change order-notifications. Update Purpose after archive.
## Requirements
### Requirement: 订单状态变更通知
订单状态变更时系统 SHALL 通知用户。

#### Scenario: 订单确认
- **WHEN** 管理员将订单状态从 `submitted` 更新为 `confirmed`
- **THEN** 系统向用户发送"订单已确认"通知

#### Scenario: 开始配送
- **WHEN** 管理员将订单状态更新为 `delivering`
- **THEN** 系统向用户发送"配送中"通知

#### Scenario: 配送完成
- **WHEN** 管理员将订单状态更新为 `completed`
- **THEN** 系统向用户发送"配送完成"通知

#### Scenario: 订单取消不通知
- **WHEN** 管理员取消订单
- **THEN** 系统不自动发送通知（管理员应手动联系用户）

#### Scenario: 通知渠道选择
- **WHEN** 需要发送状态变更通知
- **THEN** 根据订单关联的用户信息，选择 SMS（有手机号）和/或 Email（有邮箱）发送


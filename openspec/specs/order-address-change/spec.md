# order-address-change Specification

## Purpose
TBD - created by archiving change user-self-service. Update Purpose after archive.
## Requirements
### Requirement: 修改订单配送地址
用户 SHALL 可以修改未开始配送的订单地址。

#### Scenario: 修改成功
- **WHEN** 用户请求 `PATCH /api/auth/orders/{order_no}/address` 提交 `{suburb, address}`
- **THEN** 系统校验订单属于当前用户且状态为 `submitted` 或 `confirmed`
- **THEN** 更新订单的 `suburb` 和 `address`

#### Scenario: 不允许修改已配送订单
- **WHEN** 用户尝试修改 `delivering`/`completed`/`cancelled` 状态的订单地址
- **THEN** 返回错误 "该订单地址无法修改"

#### Scenario: 前端显示修改入口
- **WHEN** 用户在 MyOrdersView 查看状态为 `submitted` 或 `confirmed` 的订单
- **THEN** 显示"修改地址"按钮


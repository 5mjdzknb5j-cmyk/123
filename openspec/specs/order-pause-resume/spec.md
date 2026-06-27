# order-pause-resume Specification

## Purpose
TBD - created by archiving change user-self-service. Update Purpose after archive.
## Requirements
### Requirement: 暂停配送
用户 SHALL 可以对进行中的订单申请暂停配送。

#### Scenario: 设置暂停日期
- **WHEN** 用户请求 `POST /api/auth/orders/{order_no}/pause` 提交 `{pause_from, pause_to}`
- **THEN** 系统校验订单属于当前用户且状态为 `submitted` 或 `confirmed`
- **THEN** 更新 `Order.pause_from` 和 `Order.pause_to`

#### Scenario: 无效状态暂停
- **WHEN** 用户尝试暂停 `delivering`/`completed`/`cancelled` 状态的订单
- **THEN** 返回错误 "该订单无法暂停"

#### Scenario: 取消暂停
- **WHEN** 用户请求 `DELETE /api/auth/orders/{order_no}/pause`
- **THEN** 清空 `pause_from` 和 `pause_to`

### Requirement: 配送清单排除暂停订单
配送清单 SHALL 自动排除暂停期内的订单。

#### Scenario: 暂停期内查询配送清单
- **WHEN** 管理员查看配送清单，日期在某订单的 `pause_from` ~ `pause_to` 范围内
- **THEN** 该订单不出现在配送清单中


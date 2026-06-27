# dietary-notes Specification

## Purpose
TBD - created by archiving change user-self-service. Update Purpose after archive.
## Requirements
### Requirement: 忌口备注管理
用户 SHALL 可以在个人中心管理忌口/过敏备注。

#### Scenario: 查看忌口备注
- **WHEN** 用户访问个人中心
- **THEN** 显示当前 `default_note` 内容

#### Scenario: 编辑忌口备注
- **WHEN** 用户修改忌口备注并保存
- **THEN** 更新 `User.default_note` 字段

### Requirement: 下单自动填充忌口备注
OrderModal SHALL 自动填充已登录用户的忌口备注。

#### Scenario: 已登录用户下单
- **WHEN** 已登录用户打开 OrderModal 到配送信息步骤
- **THEN** `delivery_note` 字段自动填充 `User.default_note` 的内容
- **THEN** 用户可以修改填充的内容

#### Scenario: 未登录用户下单
- **WHEN** 未登录用户下单
- **THEN** `delivery_note` 字段为空，用户手动填写


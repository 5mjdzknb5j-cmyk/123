# user-address-management Specification

## Purpose
TBD - created by archiving change user-self-service. Update Purpose after archive.
## Requirements
### Requirement: 用户地址 CRUD
系统 SHALL 支持用户管理多个配送地址。

#### Scenario: 查看地址列表
- **WHEN** 用户请求 `GET /api/auth/addresses`
- **THEN** 返回该用户的所有地址，按 `is_default` DESC + `created_at` DESC 排序

#### Scenario: 新增地址
- **WHEN** 用户请求 `POST /api/auth/addresses` 提交 `{label, suburb, address}`
- **THEN** 创建新地址记录关联到当前用户
- **THEN** 如果是用户第一个地址，自动设为默认

#### Scenario: 修改地址
- **WHEN** 用户请求 `PUT /api/auth/addresses/{id}` 修改地址信息
- **THEN** 更新对应地址记录（仅允许修改自己的地址）

#### Scenario: 删除地址
- **WHEN** 用户请求 `DELETE /api/auth/addresses/{id}`
- **THEN** 删除对应地址记录（仅允许删除自己的地址）

#### Scenario: 设为默认地址
- **WHEN** 用户请求 `PATCH /api/auth/addresses/{id}/default`
- **THEN** 将该地址设为默认，其他地址取消默认

### Requirement: 下单时选择已有地址
OrderModal SHALL 支持从已有地址中选择。

#### Scenario: 已登录用户下单
- **WHEN** 已登录用户打开 OrderModal 到配送信息步骤
- **THEN** 如果用户有已保存的地址，显示地址列表供选择
- **THEN** 默认地址自动选中并填充表单

#### Scenario: 未登录用户下单
- **WHEN** 未登录用户打开 OrderModal
- **THEN** 行为与当前一致，手动填写所有字段


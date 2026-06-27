# placement-image-ui Specification

## Purpose
TBD - created by archiving change image-upload. Update Purpose after archive.
## Requirements
### Requirement: OrderModal 放置照片上传
OrderModal 配送信息步骤 SHALL 提供放置位置照片上传功能。

#### Scenario: 上传放置照片
- **WHEN** 用户在 OrderModal 步骤2 点击上传区域或拖拽图片
- **THEN** 图片上传到服务器，返回 URL 存储到 `placement_image` 字段
- **THEN** 上传成功后显示缩略图预览

#### Scenario: 使用默认照片
- **WHEN** 已登录用户有 `default_placement_image` 设置
- **THEN** 自动填充默认照片并显示缩略图
- **THEN** 用户可以替换或删除

### Requirement: 用户默认放置照片管理
用户个人中心 SHALL 支持设置默认放置位置照片。

#### Scenario: 设置默认照片
- **WHEN** 用户在 MyProfileView 上传放置位置照片
- **THEN** 更新 `User.default_placement_image` 为上传的图片 URL

#### Scenario: 删除默认照片
- **WHEN** 用户点击删除默认照片
- **THEN** 清空 `User.default_placement_image`

### Requirement: 配送清单显示照片
后台配送清单 SHALL 显示订单的放置位置照片。

#### Scenario: 有照片的订单
- **WHEN** 配送清单中的订单有 `placement_image`
- **THEN** 显示缩略图，点击可放大查看

#### Scenario: 无照片的订单
- **WHEN** 订单没有 `placement_image`
- **THEN** 显示占位符或空白


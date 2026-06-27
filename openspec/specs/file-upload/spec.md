# file-upload Specification

## Purpose
TBD - created by archiving change image-upload. Update Purpose after archive.
## Requirements
### Requirement: 文件上传 API
系统 SHALL 提供 `POST /api/upload` 端点接收图片上传。

#### Scenario: 上传成功
- **WHEN** 客户端发送 `multipart/form-data` 请求，包含 `file` 字段
- **THEN** 系统保存文件到 `uploads/` 目录，使用 UUID 文件名
- **THEN** 返回 `{"ok": true, "data": {"url": "/uploads/<uuid>.<ext>"}}`

#### Scenario: 文件类型限制
- **WHEN** 上传文件类型不是 JPEG/PNG/WebP
- **THEN** 返回 `{"ok": false, "msg": "仅支持 JPEG/PNG/WebP 格式"}`

#### Scenario: 文件大小限制
- **WHEN** 上传文件大于 5MB
- **THEN** 返回 `{"ok": false, "msg": "文件大小不能超过 5MB"}`

#### Scenario: 文件名安全
- **WHEN** 上传任意文件名的图片
- **THEN** 系统使用 UUID 重命名文件，保留原始扩展名

### Requirement: 静态文件服务
系统 SHALL 通过 HTTP 提供已上传文件的访问。

#### Scenario: 访问上传的图片
- **WHEN** 客户端请求 `GET /uploads/<filename>`
- **THEN** 返回对应的图片文件


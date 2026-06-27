## Why

`Order.placement_image` 和 `User.default_placement_image` 字段已存在于数据库中，但系统没有任何上传接口和前端 UI。配送员需要知道具体的放置位置（如门口、信箱旁等），照片是最直观的方式。实现图片上传可以完善配送体验链路。

## What Changes

- 后端新增通用文件上传 API（`POST /api/upload`），将图片保存到本地 `uploads/` 目录并返回访问 URL
- 后端通过 Nginx 或 FastAPI StaticFiles 提供图片访问
- 前端 OrderModal 配送信息步骤新增"放置位置照片"上传组件
- 用户个人中心可以设置默认放置位置照片
- 后台配送清单页面显示放置位置照片缩略图
- 上传限制：单张最大 5MB，仅限 JPEG/PNG/WebP 格式

## Capabilities

### New Capabilities
- `file-upload`: 通用图片上传 API 与存储
- `placement-image-ui`: 下单流程和个人中心的放置照片上传 UI

### Modified Capabilities

## Impact

- **后端**: 新增 `routers/upload.py`；`main.py` 挂载 `/uploads` 静态文件目录
- **前端**: 修改 `OrderModal.vue` 步骤2 加上传组件；修改 `MyProfileView.vue` 加默认照片管理
- **部署**: 需要在服务器/Docker 挂载 `uploads/` 持久化目录；Nginx 需要配置 `/uploads` 路径
- **存储**: 初期使用本地磁盘存储，后续可迁移到 S3

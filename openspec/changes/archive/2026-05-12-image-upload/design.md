## Context

`Order.placement_image` 和 `User.default_placement_image` 字段已存在，类型为 `Text`，预期存储图片 URL。但系统没有上传接口，也没有存储方案。后端使用 FastAPI，部署在 Docker + Nginx 环境。

## Goals / Non-Goals

**Goals:**
- 实现通用文件上传 API，支持 JPEG/PNG/WebP 格式
- 上传后返回可访问的 URL，存储到 `placement_image` 字段
- OrderModal 配送信息步骤提供上传 UI
- 用户个人中心可设置默认放置照片
- 配送清单显示照片缩略图

**Non-Goals:**
- 不做图片裁剪/压缩（后续可加）
- 不做 S3/云存储（初期本地存储，后续迁移）
- 不做多图上传（每个订单/用户一张）

## Decisions

### 1. 存储方案
使用本地磁盘 `backend/uploads/` 目录。文件名使用 UUID 避免冲突。FastAPI 通过 `StaticFiles` 挂载提供访问。Docker 部署时通过 volume 持久化。

替代方案：S3——更可靠但增加复杂度和成本。初期用户量小，本地足够。代码设计预留切换接口。

### 2. 上传接口
`POST /api/upload` 接收 `multipart/form-data`，字段名 `file`。返回 `{"ok": true, "data": {"url": "/uploads/xxx.jpg"}}`。限制：单文件最大 5MB，仅 JPEG/PNG/WebP。不需要登录即可上传（因为下单不强制登录）。

### 3. 前端组件
使用原生 `<input type="file" accept="image/*">` + 拖拽区域，不依赖 Element Plus 的 Upload 组件（OrderModal 是自定义样式）。上传成功后显示缩略图预览。

### 4. 安全性
- 文件类型白名单校验（检查 MIME type 和扩展名）
- 文件大小限制（FastAPI `UploadFile` + 手动校验）
- 文件名用 UUID 重命名，防止路径遍历

## Risks / Trade-offs

- **[风险] 磁盘空间** → 单图 5MB 上限，初期用户少问题不大；后续加清理脚本
- **[风险] Docker 重建丢数据** → 必须配置 volume mount
- **[取舍] 不做图片压缩** → 5MB 上限已经合理，用户手机拍照通常 2-3MB

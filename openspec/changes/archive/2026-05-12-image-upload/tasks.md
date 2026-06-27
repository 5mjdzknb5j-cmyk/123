## 1. 后端上传 API

- [x] 1.1 新建 `routers/upload.py`：`POST /api/upload` 端点，接收 multipart/form-data，验证类型和大小，保存到 `uploads/` 目录
- [x] 1.2 `main.py` 注册 `upload.router` 并挂载 `/uploads` StaticFiles
- [x] 1.3 确保 `uploads/` 目录存在（启动时自动创建）

## 2. 前端上传组件 & 下单集成

- [x] 2.1 新建 `components/ImageUploader.vue`：封装拖拽上传 + 预览 + 删除功能
- [x] 2.2 `OrderModal.vue` 步骤2 新增放置照片上传区域，使用 `ImageUploader` 组件
- [x] 2.3 `OrderModal.vue` 提交时将 `placement_image` URL 传给后端

## 3. 用户默认放置照片

- [x] 3.1 `MyProfileView.vue` 新增默认放置照片上传/管理区块
- [x] 3.2 `OrderModal.vue` 已登录用户自动填充 `default_placement_image`

## 4. 管理后台展示

- [x] 4.1 配送清单页面 `DeliveryView.vue`（如有）显示 `placement_image` 缩略图
- [x] 4.2 订单详情弹窗显示放置照片

## 5. 部署配置

- [x] 5.1 `docker-compose.yml` 新增 `uploads` volume 挂载
- [x] 5.2 Nginx 配置 `/uploads` 路径代理

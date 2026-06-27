## Context

当前 `site_content` 表以 key-value 形式存储文本信息 (包括 `wechat_id`, `whatsapp` 等)。后台 `ContentView.vue` 提供通用内容编辑。前端通过 `useContentStore` 加载所有内容键值对。已有 `/api/upload` 端点支持图片上传。

## Goals / Non-Goals

**Goals:**
- 后台可配置社交媒体账号信息和 QR 码图片
- 前端多个页面展示统一风格的联系入口
- QR 码图片可通过后台上传替换

**Non-Goals:**
- 不实现实时消息/在线客服功能
- 不改变现有 site_content 数据结构 (复用 key-value)
- 不对接微信/WhatsApp API

## Decisions

### 1. 存储: site_content 复用 vs 新建专用表

**选择**: 复用 `site_content` 表，使用约定 key 前缀 (`social_`) 存储。QR 码图片通过已有 `/api/upload` 上传后，将图片 URL 存入 `site_content` value。

**理由**: 避免新建表，`site_content` 已有完整的 CRUD 端点和前端加载逻辑。增加约定 key 即可 (如 `social_wechat_id`, `social_wechat_qr`, `social_whatsapp_name`, `social_whatsapp_qr`, `social_xhs_id`, `social_xhs_qr`, `social_service_hint`)。

### 2. 前端展示: 每处单独实现 vs 统一组件

**选择**: 创建 `ContactWidget.vue` 组件，接受 `mode` prop 控制展示形态:
- `hint`: 单行文字提示 (用于首屏、下单页)
- `card`: 带 QR 码的卡片 (用于页脚、订单成功页)
- `alert`: 区域未开通引导 (用于配送区域查询)

**理由**: 统一组件保证风格一致，减少重复代码。

### 3. Admin 配置: 独立页面 vs 合并到 ContentView

**选择**: 在 admin 中新增独立的 "社交媒体配置" 页面 (`SocialConfigView.vue`)，提供专用表单而非通用 key-value 编辑。

**理由**: 专用表单对操作者更友好 (直接看到"微信号"、"上传 QR 码"等标签)，而非手动管理 key 名称。

## Risks / Trade-offs

- **[权衡] 复用 site_content 导致 key 命名需约定 → 文档化 key 前缀规则
- **[风险] QR 码图片尺寸过大影响加载 → 上传时自动压缩 (复用已有逻辑)

## Why

方案要求微信客服、WhatsApp、小红书等社交媒体入口在首页首屏、配送区域查询、下单页、订单成功页、页脚、FAQ 等 6+ 个位置展示。当前 `site_content` 表的 key-value 存储了基本文本信息 (wechat_id, whatsapp 等)，但缺少 QR 码图片管理和统一的前端展示组件。后台也无法方便地上传和替换 QR 码图片。

## What Changes

- **后台新增社交媒体配置页面**: 管理微信号/QR码、WhatsApp联系人/QR码、小红书号/QR码，以及客服提示语和显示位置控制
- **前端新增 `ContactWidget.vue`**: 统一的社交媒体/客服联系入口组件，可在多个页面复用
- **在 6 个位置植入联系入口**: 首页首屏(轻提示)、配送区域(未开通引导)、下单页(支付附近)、订单成功页、页脚(完整模块)、FAQ下方
- **QR 码图片管理**: 支持通过后台上传/替换微信、WhatsApp、小红书二维码图片
- **设计保持黑白灰基调**: QR 码模块使用白底、浅灰边框、大圆角，平台图标可保留原色

## Capabilities

### New Capabilities
- `social-config-admin`: 后台社交媒体/联系方式配置管理
- `contact-widget`: 前端可复用的社交媒体联系入口组件

### Modified Capabilities

## Impact

- **后端**: 扩展 `site_content` 或新增专用表存储 QR 码图片路径；admin router 新增配置端点
- **前端**: 新增 `ContactWidget.vue`；修改 `HeroSection.vue`, `DeliveryArea.vue`, `OrderModal.vue`, `PaymentSuccessView.vue`, `SiteFooter.vue`
- **Admin 前端**: 新增 `SocialConfigView.vue` 页面
- **依赖**: 复用已有的图片上传功能

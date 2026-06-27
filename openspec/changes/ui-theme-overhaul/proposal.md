## Why

当前官网采用蓝色 + 暖橙 SaaS 模板风格，与"饭师傅 · 小饭桌"作为悉尼本地预约制家常餐订阅服务的高端定位不符。首屏依赖真实食物大图 (hero-bento.jpg)，但早期无法保证摄影质量统一，图片质量不稳定会拉低品牌感。需要将全站视觉转为黑白灰极简高级风格，通过设计语言而非食物照片建立品牌调性。

## What Changes

- **全站色彩系统重构**: 删除蓝色 (`--blue`) / 暖橙 (`--warm`) 主色调，替换为炭黑、深灰、银灰、纯白、冷白色系。功能色仅保留低饱和冰灰蓝、灰绿等用于模块区分
- **Hero 首屏重设计**: 移除真实食物大图，改用抽象 Weekly Meal Plan 卡片 (Mon-Fri, 每天 "两菜 · 两饭")；更新文案为"好好吃饭，营养省心"；主按钮改为黑色/深墨绿实体，副按钮改为白底黑边
- **按钮系统统一**: 全站主按钮改为深色实体 (炭黑/深墨绿)，副按钮改为白底黑边描边
- **品牌文案更新**: 品牌口号统一为"好好吃饭，营养省心"；定位句改为"悉尼本地预约制家常餐订阅服务"
- **菜单模块改为纯文字**: MenuTabs 改为文字菜单卡片 (星期 + 日期 + 菜名 + 口味标签)，不放菜品照片
- **新增 FSS 食品安全模块**: 独立 section，标题"看得见的安心"，展示 FSS 证书和备餐流程说明
- **套餐卡片更新**: 周卡白色卡片、月卡深色卡片，突出差异
- **页脚更新**: 加入社交媒体联系方式区域 (微信、WhatsApp、小红书)
- **导航栏更新**: CapsuleNav 按钮颜色适配新色系，订阅按钮改为深色

## Capabilities

### New Capabilities
- `bw-theme`: 黑白灰极简色彩系统与全站按钮/排版风格定义
- `hero-redesign`: 首屏重新设计，抽象周计划卡片替代食物大图
- `fss-safety-section`: FSS 食品安全独立展示模块
- `text-menu-cards`: 纯文字菜单卡片展示 (无菜品图片)

### Modified Capabilities

## Impact

- **前端样式文件**: `variables.css`, `base.css` 全量改写色彩变量
- **前端组件**: `HeroSection.vue`, `BrandSection.vue`, `UspGrid.vue`, `MenuTabs.vue`, `SiteFooter.vue`, `CapsuleNav.vue`, `PlanCard.vue`, `HowSteps.vue`, `DeliveryArea.vue`, `RedeemSection.vue`, `OrderModal.vue`, `LoginModal.vue` (12+ 组件)
- **静态资源**: 移除 `hero-bento.jpg` 依赖，可能新增线性图标 SVG
- **后端**: 无后端改动
- **依赖**: 无新依赖

## Context

当前 admin `MenusView.vue` 通过文本输入框直接输入 dish1, dish2 名称。Menu 模型有 `dish1`, `dish2`, `drink` 字段。没有独立的菜品实体。

## Goals / Non-Goals

**Goals:**
- 建立菜品库，菜品按分类管理
- 后台排菜单时从菜品库选取
- 生成可分享的菜单图片

**Non-Goals:**
- 不做菜品图片管理 (第一版纯文字菜品库)
- 不做自动菜单排配 (只提供搭配规则提示)
- 不做菜品定价 (菜品库不涉及价格)

## Decisions

### 1. 菜品库数据模型

**选择**: 新建 `dishes` 表: id, name, category (enum: main/secondary/vegetable/egg/tofu), spice_level (0-3), flavor_tags (JSON array), description, status (active/archived), created_at.

菜单表保留现有 `dish1`, `dish2` 文本字段 (向后兼容)，新增 `dish1_id`, `dish2_id` 外键指向 dishes 表 (可选)。

**理由**: 文本字段保证向后兼容，外键支持从菜品库选取但不强制。

### 2. 搭配规则提示实现

**选择**: 纯前端逻辑。在 MenusView 排菜单时，根据当周已选菜品检查规则并显示警告提示 (非强制阻断)。

规则:
- 每天 1 道主菜 + 1 道配菜
- 不要一天两个重口 (同时高辣度)
- 红烧/炖/焖主菜配清爽菜
- 一周辣菜 <=2 天
- 牛羊肉不连续两天
- 鱼类每周 <=1 次

**理由**: 规则是建议性的，不应强制限制管理员排菜自由度。

### 3. 菜单分享图生成

**选择**: 使用 html2canvas 在前端生成。创建一个隐藏的 HTML 模板 (周菜单卡片 + 品牌口号 + 社交二维码)，渲染后转为 Canvas 再导出为 PNG。

**替代方案**: 后端 Pillow/wkhtmltoimage → 增加服务器依赖，不如前端生成灵活。

分享图内容:
- 标题: "饭师傅 · 小饭桌 下周菜单"
- 周一到周五每天: 日期 + 菜品一 + 菜品二
- 底部: 品牌口号 + 微信 fanshifu2026 + 小红书 fanshifu2026 + QR 码

## Risks / Trade-offs

- **[风险] html2canvas 渲染质量**: 部分 CSS 不支持 → 使用简单 CSS，避免复杂效果
- **[权衡] 菜品库不含图片 → 后期摄影质量统一后再逐步加入
- **[权衡] 搭配规则不强制 → 管理员保留完全控制权

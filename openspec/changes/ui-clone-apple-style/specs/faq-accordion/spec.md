# faq-accordion

## Summary
FAQ 改为手风琴展开/收起样式。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-circle-question"></i> 常见问题`
- 标题："还想问点什么？"

### REQ-2: FAQ 列表
- 最大宽度 760px 居中
- 每个问题是白色卡片，`--r-md` 圆角，灰色边框
- 问题行：左对齐粗体文字 + 右侧 chevron-down 图标
- 点击切换展开/收起
- 展开时 chevron 旋转 180° + 变品牌色
- 答案区域 max-height 过渡动画

### REQ-3: 内容
6 个 FAQ 项目：截单时间、每天送什么、厨房类型、月卡暂停、付款方式、配送时间

## Acceptance Criteria
- 手风琴展开/收起动画流畅
- chevron 旋转正确
- 仅一个问题展开时其他保持收起

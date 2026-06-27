# delivery-apple

## Summary
配送范围改为紫色渐变卡片 + Postcode 查询 + Pill 列表。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-truck-fast"></i> 配送范围`（紫色）
- 标题："你的家在配送范围吗？"
- 副标题：说明查询方式和覆盖区域

### REQ-2: 查询卡片
- 渐变背景 `linear-gradient(135deg, #F4E8FB 0%, #FFFFFF 100%)`
- `--r-lg` 圆角 + 灰色边框
- 输入框（Postcode，最大 4 位，数字键盘）+ 紫色检查按钮
- 查询结果：成功绿色底 / 失败红色底

### REQ-3: 已覆盖区域列表
- pill 标签：白底 + 灰色边框 + 区域名 + postcode
- flex-wrap 自动换行

## Acceptance Criteria
- 查询交互正常（保留现有逻辑）
- 紫色视觉风格一致
- pill 列表正确显示

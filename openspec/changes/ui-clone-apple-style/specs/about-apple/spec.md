# about-apple

## Summary
关于我们改为左大右小双栏布局 + 深色统计卡。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-store"></i> 关于我们`
- 标题："我们到底是谁？"
- 副标题：品牌介绍

### REQ-2: 大卡片（左侧）
- 深色渐变背景 `linear-gradient(135deg, #1D1D1F 0%, #2A2A2D 100%)`
- 绿色渐变商业厨房图标
- 白色标题 + 半透明白色描述文字
- 底部 4 个统计数字（2×2 网格）：FSS / 5 天 / 2+1 / 22:00
- 统计数字品牌橙色，标签半透明白色
- 顶部 border-top 分割线 `rgba(255,255,255,0.12)`

### REQ-3: 小卡片（右侧，2 个堆叠）
- FSS 食品安全卡：蓝色渐变图标
- 低油低盐卡：橙色渐变图标
- 白底、灰色描述文字

### REQ-4: 网格布局
- 移动端：1 列
- ≥820px：左 1.4fr + 右 1fr

## Acceptance Criteria
- 深色大卡片视觉突出
- 统计数字正确显示
- 响应式双栏布局

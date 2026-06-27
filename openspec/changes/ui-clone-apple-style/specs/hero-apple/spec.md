# hero-apple

## Summary
Hero 首屏改为全屏左下角排版 + 渐变标题 + 光晕动画 + 徽章行。

## Requirements

### REQ-1: 全屏布局
- `min-height: 100svh`，背景渐变 `linear-gradient(180deg, #FFF8F5 0%, #FFFFFF 60%, #FAFAFB 100%)`
- 内容区在左下角（flex: column + justify-content: flex-end）

### REQ-2: 背景光晕
- 两个 radial-gradient 圆形（品牌橙色 22% 和金色 16%）
- 缓慢缩放+位移的呼吸动画（14s / 18s infinite）

### REQ-3: Eyebrow 标签
- pill 形状，毛玻璃背景
- 图标 + "悉尼西区 · 中式家常便当" + 绿色营业状态灯（脉冲动画）

### REQ-4: 标题
- 两行：第一行"好好吃饭，" 普通黑色
- 第二行"营养省心。" 渐变色（品牌橙 → 金色），`background-clip: text`
- 字号 `clamp(40px, 13vw, 88px)`

### REQ-5: 副标题
- "商业厨房现做 · 每天两菜一汤 · 周一至周五准时送达。"
- 灰色，`clamp(15px, 4.2vw, 19px)`

### REQ-6: CTA 按钮行
- 主按钮"立即预约"（黑底白字，pill 形，hover 变品牌色 + 缩放）
- 次按钮"查看下周菜单"（白底灰边框，毛玻璃，hover 边框变黑）

### REQ-7: 底部徽章行
- 三个 pill 徽章：FSS（蓝圆图标）、商业厨房（绿圆图标）、低油低盐（橙圆图标）
- 每个徽章左侧圆形图标 + 右侧两行文字（粗体标题 + 小字说明）
- 顶部有 border-top 分割线

## Acceptance Criteria
- 首屏填满视口高度
- 光晕动画流畅
- 标题渐变色正确显示
- 营业灯脉冲动画正常
- 移动端和桌面端均正确排版

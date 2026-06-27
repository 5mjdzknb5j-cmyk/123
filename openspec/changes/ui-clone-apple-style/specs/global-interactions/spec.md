# global-interactions

## Summary
全局交互效果：Reveal 滚动动画、Toast 提示、平滑滚动。

## Requirements

### REQ-1: Reveal 动画
- `.reveal` 类元素：初始 `opacity: 0; transform: translateY(20px)`
- 进入视口时添加 `.in` 类，过渡到 `opacity: 1; translateY(0)`
- 使用 IntersectionObserver 实现

### REQ-2: Toast 提示
- 固定顶部居中，pill 形状
- 三种状态：默认黑色、成功绿色（.ok）、错误红色（.err）
- 滑入/滑出动画（translateY）

### REQ-3: 平滑滚动
- `html { scroll-behavior: smooth; scroll-padding-top: var(--nav-h); }`
- 带 `.js-scroll` 类的链接点击时平滑滚动到目标锚点
- 移动端菜单展开时点击链接自动关闭菜单

### REQ-4: 营业状态灯
- 根据当前时间判断是否营业中
- 营业中：绿色脉冲动画 + "正在营业"
- 休息中：灰色无动画 + "已休息"

## Acceptance Criteria
- Reveal 动画在滚动时触发
- Toast 显示和消失动画正常
- 锚点滚动偏移正确（不被固定导航遮挡）

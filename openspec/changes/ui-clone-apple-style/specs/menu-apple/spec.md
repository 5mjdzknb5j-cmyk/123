# menu-apple

## Summary
菜单模块改为 iOS 分段 Tab 控件 + 粉红色调 5 天网格卡片。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-utensils"></i> 每周菜单`
- 标题："每天换样，吃不腻。"
- 副标题：描述菜单组成

### REQ-2: Tab 切换器
- iOS 分段控件样式：pill 形灰色背景条 `var(--gray-100)`
- 两个 tab："本周菜单 · M/D-M/D" / "下周菜单 · M/D-M/D"
- 活跃 tab 有白色滑动指示器（带 shadow-sm），通过 transform 滑动切换
- 切换时面板有 fadeUp 动画

### REQ-3: 5 天菜单网格
- 每天一张卡片：白底、`--r-md` 圆角、border + shadow-sm
- 顶部 label 行：左侧"周一"粉红色，右侧"DAY 1"灰色
- 菜品列表：每项前有粉色圆点图标
- 汤/饮品项样式不同（side 类，12px 字号，灰色）
- 移动端 1 列 → ≥640px 2 列 → ≥920px 5 列

### REQ-4: 底部菜单说明
- 粉色底 pill 提示：`<i class="fas fa-info-circle"></i> 菜单 = 每天 2 道菜 + 1 份汤或饮品。配送日：周一至周五。`

### REQ-5: 卡片交互
- hover 上浮 2px + 阴影加深

## Acceptance Criteria
- Tab 指示器滑动动画流畅
- 5 天卡片正确响应式布局
- 粉红色调一致

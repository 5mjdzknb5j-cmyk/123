# design-tokens

## Summary
重写 CSS 设计变量体系，引入 Apple/iOS 风格的完整 token 系统。

## Requirements

### REQ-1: 品牌色
- `--brand: #E85A3C`（红橙）、`--brand-dark: #C8482D`、`--brand-light: #FF7757`、`--brand-tint: #FFEDE7`

### REQ-2: 模块主题色
- `--c-plan-basic: #5AC8FA`（蓝）、`--c-plan-basic-dark: #007AFF`、`--c-plan-basic-bg: #EBF5FF`
- `--c-plan-month: #E85A3C`、`--c-plan-month-dark: #1D1D1F`
- `--c-kitchen: #34C759`（绿）+ bg
- `--c-fss: #007AFF`（蓝）+ bg
- `--c-health: #FF9500`（橙黄）+ bg
- `--c-delivery: #AF52DE`（紫）+ bg
- `--c-cutoff: #FF3B30`（红）+ bg
- `--c-menu: #FF2D55`（粉红）+ bg

### REQ-3: 灰阶系统
- `--gray-50` 到 `--gray-900` 共 10 级灰阶，对应 iOS 系统灰色

### REQ-4: 字体
- `--font-sans`: `-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', 'PingFang SC', 'Noto Sans SC', 'Microsoft YaHei', Inter, system-ui, sans-serif`
- Google Fonts 加载 Inter + Noto Sans SC（权重 300-800）

### REQ-5: 阴影层级
- `--shadow-sm` / `--shadow-md` / `--shadow-lg` / `--shadow-xl` 四级

### REQ-6: 圆角体系
- `--r-sm: 10px` / `--r-md: 14px` / `--r-lg: 20px` / `--r-xl: 28px` / `--r-full: 999px`

### REQ-7: 缓动函数
- `--ease-out`, `--ease-spring`, `--ease-in-out`

### REQ-8: 全局 Reset
- `box-sizing: border-box`、`-webkit-font-smoothing: antialiased`、`scroll-behavior: smooth`、`scroll-padding-top: var(--nav-h)`

## Acceptance Criteria
- 所有 CSS 变量在 `:root` 中定义
- 全局 reset 生效
- 不影响后台管理界面

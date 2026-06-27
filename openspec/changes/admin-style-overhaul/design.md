## Context

后台当前使用 Element Plus 默认深色侧边栏 + 灰色背景，前台已完成 Apple-style 品牌升级（CSS 变量体系、磨砂效果、大圆角），两者视觉差异明显。后台部分页面在 1366px 以下屏幕出现表格列溢出、筛选栏挤压等问题。

前台 CSS 变量体系定义在 `assets/main.css`：`--brand`、`--r-md`、`--r-xl`、`--shadow-sm`、`--gray-*` 等。

## Goals / Non-Goals

**Goals:**
- 后台侧边栏、卡片、弹窗、表格与前台品牌风格统一
- 解决表格溢出、筛选栏挤压等布局问题
- 保持 Element Plus 组件功能完整，仅覆盖视觉层
- 窄屏（≤1366px）可用性保障

**Non-Goals:**
- 不重写后台业务逻辑
- 不改变后台路由结构
- 不引入新 UI 框架（继续用 Element Plus）
- 不做后台移动端全适配（后台主要在桌面使用）

## Decisions

1. **新增 `admin-theme.css`** — 在 `AdminLayout.vue` 中 import，全局覆盖 Element Plus 的 `--el-border-radius-base`、`--el-box-shadow-*`、`--el-color-primary` 等变量，统一映射到前台的 `--brand`、`--r-md` 等
2. **侧边栏改浅色** — 背景从 `#1f2937` 改为 `#fafafa` + 右侧细边框，字色深色，active 使用品牌色背景圆角 pill
3. **el-card 统一** — `border-radius: 16px`、`box-shadow` 使用前台 `--shadow-sm`、去除 `border`
4. **el-dialog 统一** — `border-radius: 20px`、标题加粗居中、padding 增大
5. **el-table 防溢出** — 外层 `overflow-x: auto`、设置 `min-width`，窄屏横向滚动
6. **DashboardView 卡片** — 统计卡片改为带品牌色渐变 icon + 圆角 + 微阴影
7. **LoginView** — 背景渐变改为前台品牌色系

## Risks / Trade-offs

- Element Plus CSS 变量覆盖可能在升级时被新默认值覆盖 → 用 `admin-theme.css` 集中管理便于维护
- 浅色侧边栏在强光环境下对比度较低 → active 项用品牌色加深背景确保可识别
- 全局覆盖样式可能影响弹窗嵌套组件 → 使用 `.admin-layout` 作用域限制

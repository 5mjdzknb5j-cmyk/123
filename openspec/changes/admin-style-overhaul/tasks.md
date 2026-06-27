## 1. 全局主题文件

- [x] 1.1 创建 `frontend/src/assets/admin-theme.css`，定义 Element Plus CSS 变量覆盖（`--el-color-primary`、`--el-border-radius-base`、`--el-box-shadow`、`--el-font-family` 等）
- [x] 1.2 在 `AdminLayout.vue` 中 import `admin-theme.css`

## 2. AdminLayout 侧边栏重设计

- [x] 2.1 侧边栏背景改为浅色 `#fafafa`，文字深色，右侧细边框分隔
- [x] 2.2 菜单 active 项改为品牌色 pill 样式（深色背景 + 白色文字 + 8px 圆角 + 过渡动画）
- [x] 2.3 顶部标题区改深色文字 + 底部分隔线
- [x] 2.4 底部退出按钮样式统一为品牌风格
- [x] 2.5 侧边栏 ≤1200px 折叠为图标模式（el-menu collapse + 响应式检测）

## 3. LoginView 品牌对齐

- [x] 3.1 登录页背景渐变改为深色品牌色系（`#1a1a1a` → `#333`）
- [x] 3.2 登录卡片圆角改 20px，阴影柔和化

## 4. DashboardView 卡片升级

- [x] 4.1 统计卡片加 16px 圆角 + 左侧品牌色竖条 accent
- [x] 4.2 数值字号改 28px 加粗，标签字号 13px
- [x] 4.3 卡片表格（近期预约、开放周期）样式统一为圆角卡片

## 5. 表格溢出修复

- [x] 5.1 全局 admin 表格添加 `overflow-x: auto` 包裹容器样式（在 admin-theme.css 中）
- [x] 5.2 OrdersView 筛选栏改为 flex wrap 布局，间距均匀，防挤压
- [x] 5.3 DeliveryView 表格图片列 40x40 圆角缩略图样式修复

## 6. Dialog 样式统一

- [x] 6.1 全局 el-dialog 覆盖：20px 圆角、标题 18px 加粗居中、padding 24px
- [x] 6.2 PlansView 编辑弹窗字段布局修复，防溢出
- [x] 6.3 DishLibraryView / CyclesView 弹窗样式对齐

## 7. 页面级微调

- [x] 7.1 所有后台页面标题统一为 h2 / 24px / 700 / margin-bottom 24px
- [x] 7.2 表单 label 宽度统一 100px，item 间距 20px
- [x] 7.3 ContentView / MenusView / AreasView 等剩余页面溢出检查和修复

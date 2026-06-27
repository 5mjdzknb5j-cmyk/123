## Why

后台管理界面目前使用 Element Plus 默认样式，与前台 Apple-style 品牌风格脱节。侧边栏/主内容区配色生硬、部分页面存在表格溢出和筛选栏挤压问题，在不同分辨率下体验不一致。统一视觉语言可提升运营效率和品牌专业感。

## What Changes

- AdminLayout 侧边栏改为浅色磨砂风格，与前台 CapsuleNav 视觉对齐
- 全局 admin 样式注入：圆角、阴影、间距统一使用前台 CSS 变量体系
- DashboardView 统计卡片视觉升级（渐变色、图标、动画）
- OrdersView 筛选栏两行布局 + 表格列宽自适应防溢出
- DeliveryView 表格横向滚动 + lightbox 样式统一
- PlansView 卡片编辑 dialog 样式优化
- CyclesView / MenusView / DishLibraryView 表格和 dialog 圆角统一
- LoginView 登录页改为前台品牌配色
- 全局 el-dialog / el-card / el-table 样式覆盖，统一 border-radius 和 shadow
- 移动端 / 窄屏下后台的 sidebar 折叠与内容区溢出修复

## Capabilities

### New Capabilities
- `admin-global-theme`: 后台全局主题样式覆盖（CSS 变量 + Element Plus 主题定制）
- `admin-layout-redesign`: AdminLayout 侧边栏 + 顶部信息栏视觉重设计
- `admin-page-polish`: 各业务页面样式微调与溢出修复

### Modified Capabilities

（无现有 spec 需要修改，本次变更纯 UI 层）

## Impact

- 前端 `views/admin/*.vue` 全部页面涉及样式调整
- `AdminLayout.vue` 结构性重写
- 新增 `admin-theme.css` 全局后台样式文件
- 无后端变更、无 API 变更、无数据库变更

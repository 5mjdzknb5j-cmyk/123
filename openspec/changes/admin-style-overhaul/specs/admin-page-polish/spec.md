## ADDED Requirements

### Requirement: Dashboard stat cards redesign
DashboardView 统计卡片 SHALL 使用 16px 圆角、柔和阴影、左侧有品牌色竖条 accent，数值字号 28px 加粗。

#### Scenario: Dashboard shows redesigned stat cards
- **WHEN** 管理员访问数据看板
- **THEN** 6 个统计卡片 SHALL 显示为带品牌色 accent 的圆角卡片

### Requirement: Table overflow prevention
所有后台 el-table SHALL 被包裹在 `overflow-x: auto` 容器中，表格设置 `min-width` 防止列被压缩变形。

#### Scenario: Table scrolls horizontally on narrow screen
- **WHEN** 视口宽度不足以容纳表格所有列
- **THEN** 表格 SHALL 出现水平滚动条，列宽保持可读

### Requirement: OrdersView filter layout fix
OrdersView 筛选区 SHALL 使用清晰的行列布局，各筛选项之间间距均匀，不挤压溢出。

#### Scenario: Order filters display without overflow
- **WHEN** 管理员查看订单管理页面
- **THEN** 筛选栏 SHALL 整齐排列，任何屏幕宽度下不溢出

### Requirement: Dialog style unification
所有后台 el-dialog SHALL 使用 20px 圆角、标题 18px 加粗、内部 padding 24px、footer 按钮间距 12px。

#### Scenario: Edit dialog shows unified style
- **WHEN** 管理员打开任意编辑弹窗
- **THEN** 弹窗 SHALL 显示 20px 圆角、居中标题、充足内间距

### Requirement: DeliveryView table image column
配送清单表格的 placement_image 列 SHALL 显示为 40x40 圆角缩略图，点击放大查看。

#### Scenario: Delivery table shows image thumbnails
- **WHEN** 配送清单有图片数据
- **THEN** 表格 SHALL 显示圆角缩略图，不溢出单元格

### Requirement: Page title consistency
每个后台业务页面顶部 SHALL 使用统一的 h2 标题样式：24px 字号、700 字重、底部 24px margin。

#### Scenario: All admin pages show consistent title
- **WHEN** 管理员切换后台各页面
- **THEN** 每个页面标题 SHALL 有统一的字号和间距

### Requirement: Form spacing consistency
所有后台表单（el-form）SHALL 使用统一的 label 宽度（100px）和 item 间距（20px）。

#### Scenario: Forms render with consistent spacing
- **WHEN** 管理员查看含表单的页面
- **THEN** 表单 label 和 input 间距 SHALL 一致

### Requirement: PlansView card layout
PlansView 套餐编辑 dialog 内部 SHALL 合理分布字段，避免输入框溢出 dialog 边界。

#### Scenario: Plan edit dialog fields fit within bounds
- **WHEN** 管理员编辑套餐信息
- **THEN** 弹窗内字段 SHALL 完整显示在弹窗内，不溢出

## ADDED Requirements

### Requirement: Light sidebar
AdminLayout 侧边栏背景 SHALL 改为浅色 `#fafafa`，右侧有 `1px solid #e5e5e5` 分隔线，菜单文字颜色为 `#333`。

#### Scenario: Sidebar renders in light mode
- **WHEN** 管理员访问后台
- **THEN** 侧边栏背景 SHALL 为浅色，不再是深灰 `#1f2937`

### Requirement: Active menu item pill style
活跃菜单项 SHALL 使用品牌色 `#1a1a1a` 背景 + 白色文字 + 圆角 pill（border-radius: 8px），带 0.2s 过渡动画。

#### Scenario: Selected menu item highlighted
- **WHEN** 管理员点击侧边栏某菜单项
- **THEN** 该项 SHALL 显示深色 pill 背景，文字变白色

### Requirement: Sidebar header branding
侧边栏顶部标题区域 SHALL 显示品牌名和副标题，文字颜色为深色，底部有细线分隔。

#### Scenario: Sidebar header displays brand
- **WHEN** 后台页面加载
- **THEN** 侧边栏顶部 SHALL 显示"饭师傅后台"标题和登录用户名

### Requirement: Sidebar collapse on narrow screens
当视口宽度 ≤ 1200px 时，侧边栏 SHALL 折叠为仅显示图标模式（width: 64px），鼠标 hover 展开。

#### Scenario: Sidebar auto-collapses on 1200px screen
- **WHEN** 浏览器窗口宽度 ≤ 1200px
- **THEN** 侧边栏 SHALL 折叠为仅图标模式

### Requirement: Login page brand alignment
LoginView 登录页背景渐变 SHALL 改为前台品牌色系（深灰到黑），登录卡片圆角 20px + 柔和阴影。

#### Scenario: Login page shows brand gradient
- **WHEN** 用户访问 `/admin/login`
- **THEN** 页面背景 SHALL 为深色品牌渐变，卡片白底 20px 圆角

## ADDED Requirements

### Requirement: Admin theme CSS file
系统 SHALL 提供 `frontend/src/assets/admin-theme.css` 作为后台全局主题覆盖文件，在 AdminLayout 中引入。

#### Scenario: Theme file loaded on admin pages
- **WHEN** 用户访问任意 `/admin/*` 路由
- **THEN** `admin-theme.css` 中的样式 SHALL 生效，覆盖 Element Plus 默认变量

### Requirement: Element Plus color primary override
`admin-theme.css` SHALL 将 `--el-color-primary` 映射为前台品牌色 `#1a1a1a`，`--el-color-primary-light-*` 使用灰度梯度。

#### Scenario: Primary buttons use brand color
- **WHEN** 后台页面渲染 `el-button type="primary"`
- **THEN** 按钮背景色 SHALL 为 `#1a1a1a`，hover 色为 `#333`

### Requirement: Unified border-radius
`admin-theme.css` SHALL 设置 `--el-border-radius-base: 12px`，`--el-border-radius-small: 8px`，`--el-border-radius-round: 20px`。

#### Scenario: All cards and dialogs use large radius
- **WHEN** 后台渲染 `el-card` 或 `el-dialog`
- **THEN** 圆角 SHALL 不小于 12px

### Requirement: Unified shadow tokens
`admin-theme.css` SHALL 覆盖 `--el-box-shadow` 和 `--el-box-shadow-light` 为柔和阴影（类似前台 `--shadow-sm`）。

#### Scenario: Cards show soft shadow
- **WHEN** `el-card` 渲染
- **THEN** 阴影 SHALL 为 `0 2px 12px rgba(0,0,0,0.06)` 或更柔和的值

### Requirement: Unified font stack
`admin-theme.css` SHALL 设置 `--el-font-family` 为 `-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', sans-serif`，与前台一致。

#### Scenario: Admin text uses Apple font stack
- **WHEN** 后台页面渲染任意文本
- **THEN** 字体 SHALL 回退到系统 Apple 字体栈

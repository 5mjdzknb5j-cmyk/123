## ADDED Requirements

### Requirement: 导航栏联系我们
导航栏 SHALL 包含"联系我们"入口。点击后直接展示联系方式，不要跳转到深层页面。

#### Scenario: 点击导航栏联系我们
- **WHEN** 用户点击导航栏"联系我们"
- **THEN** 直接展示微信客服号（fanshifu2026）和 WhatsApp（0433512249）
- **THEN** 提供"复制微信号"和"联系 WhatsApp"按钮

### Requirement: Footer 联系信息
Footer SHALL 显示微信号、WhatsApp 号码和邮箱地址，联系方式从后台 CMS 数据源读取。

#### Scenario: Footer 显示联系方式
- **WHEN** 用户滚动到页面底部
- **THEN** Footer 区域显示微信号、WhatsApp、邮箱

### Requirement: 复制微信号功能
微信号展示处 SHALL 提供"复制微信号"按钮，点击后复制到剪贴板并显示成功提示。

#### Scenario: 复制微信号
- **WHEN** 用户点击"复制微信号"按钮
- **THEN** 微信号复制到系统剪贴板
- **THEN** 显示"复制成功"提示

### Requirement: 联系 WhatsApp 功能
WhatsApp 展示处 SHALL 提供"联系 WhatsApp"按钮，点击后跳转到 WhatsApp 对话链接。

#### Scenario: 点击联系 WhatsApp
- **WHEN** 用户点击"联系 WhatsApp"按钮
- **THEN** 跳转到 `https://wa.me/61433512249`

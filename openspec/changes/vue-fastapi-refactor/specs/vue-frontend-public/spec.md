## ADDED Requirements

### Requirement: Apple 胶囊毛玻璃导航
系统 SHALL 实现浮动胶囊导航栏，使用 backdrop-filter 毛玻璃效果，包含品牌 Logo、锚点导航（套餐/本周菜单/使用流程/配送/关于）、登录按钮和订阅 CTA。

#### Scenario: 导航栏滚动缩放
- **WHEN** 页面滚动超过 30px
- **THEN** 导航栏高度从 54px 缩至 50px，阴影加深

#### Scenario: 导航链接高亮当前区块
- **WHEN** 用户滚动到某个 section
- **THEN** 对应导航链接高亮为蓝色（`--blue`）

### Requirement: Hero 左文右图布局
系统 SHALL 渲染 Hero 区块：左侧为标题（"每天一顿，认真做的家常饭"）、副标题、双 CTA（立即订阅 + 看本周菜单）、数据统计栏；右侧为便当图片 + 3 个浮动标签（现炒现做/铝箔保温/免费配送）。

#### Scenario: 数字动效计数
- **WHEN** 统计栏进入视口
- **THEN** 数字从 0 动效递增到目标值（1200+ 配送、98% 复订率、6 区域），使用 ease-out 缓动

#### Scenario: 图片微视差
- **WHEN** 用户滚动页面（scrollY < 600）
- **THEN** Hero 图片产生微幅视差位移（`translateY(scrollY * 0.04)px`）

### Requirement: 滚动进度条
系统 SHALL 在页面顶部显示蓝色渐变进度条，实时反映页面滚动比例。

#### Scenario: 滚动时进度更新
- **WHEN** 用户滚动页面
- **THEN** 进度条宽度按比例变化（0% → 100%）

### Requirement: USP 价值主张区块
系统 SHALL 渲染 4 卡片价值区块（少油少盐/现炒现做/铝箔保温/免费配送），使用 IntersectionObserver 逐卡片揭示动画。

#### Scenario: 滚动揭示
- **WHEN** 卡片进入视口 12%
- **THEN** 卡片从下方淡入，依次延迟 0.1s

### Requirement: 品牌沉浸区块
系统 SHALL 渲染品牌展示区块：居中 Logo 带光环/光圈动效 + 右侧 3 个编号要点（稳定供应/家常口味/支持调整）。

#### Scenario: Logo 光环动画
- **WHEN** 品牌区块进入视口
- **THEN** Logo 周围的光环（halo）和光圈（ring）播放脉冲动画

### Requirement: 套餐卡片（内嵌菜单预览）
系统 SHALL 渲染周卡和月卡两张套餐卡片，每张卡片内嵌本周菜单预览（Day1–Day5 主菜名称）和"套餐包含"清单。

#### Scenario: 套餐数据从 API 加载
- **WHEN** 首页加载完成
- **THEN** 调用 `GET /api/plans` 获取套餐列表，渲染周卡（$140/周）和月卡（$530/四周，省$30）

#### Scenario: 菜单预览嵌入卡片
- **WHEN** 套餐卡片渲染
- **THEN** 调用 `GET /api/menus/current` 获取菜单，在卡片内显示周一至周五的主菜名称

### Requirement: 本周菜单（4 周 Tab 切换）
系统 SHALL 渲染独立菜单区块，支持 4 周 Tab 切换，每周显示 Day1–Day5 菜品卡片。

#### Scenario: 切换周次
- **WHEN** 用户点击"第二周"Tab
- **THEN** 菜品卡片切换为第二周内容，带淡入动效

### Requirement: 三步使用流程
系统 SHALL 渲染 3 步流程卡片（选择套餐 → 完成支付 → 每日享用），使用 IntersectionObserver 揭示动画。

#### Scenario: 流程卡片展示
- **WHEN** 流程区块进入视口
- **THEN** 3 张卡片依次从下方淡入

### Requirement: 配送区域（Select 下拉）
系统 SHALL 提供 Suburb 下拉选择框，按已开通/即将开通/其他分组，选择后显示对应状态提示 + 4 个配送信息卡片。

#### Scenario: 选择已开通 suburb
- **WHEN** 用户选择"Burwood"
- **THEN** 显示绿色提示"✓ 覆盖您的区域 — 每日 11:00–12:30 准时送达，免费"

#### Scenario: 选择即将开通 suburb
- **WHEN** 用户选择"Chatswood"
- **THEN** 显示橙色提示"⏰ 即将开通，可留下邮箱第一时间通知"

### Requirement: 兑换码独立区块
系统 SHALL 提供兑换码输入和验证的独立区块。

#### Scenario: 验证兑换码
- **WHEN** 用户输入兑换码并点击兑换
- **THEN** 调用 `POST /api/redeem/validate` 验证，成功显示绿色提示和折扣信息

### Requirement: 三步下单弹窗
系统 SHALL 提供 3 步引导式下单弹窗：确认套餐 → 填写配送信息 → 确认支付（含兑换码 + 支付方式选择）。

#### Scenario: 完成下单
- **WHEN** 用户完成三步并确认支付
- **THEN** 调用 `POST /api/orders` 创建订单，显示成功页面（绿色 ✓ + 感谢文案）

#### Scenario: 下单中使用兑换码
- **WHEN** 用户在支付步骤输入兑换码
- **THEN** 调用 `POST /api/redeem/validate` 验证，成功后更新合计金额

#### Scenario: 选择支付方式
- **WHEN** 用户点击支付方式按钮（Apple Pay/Google Pay/银行卡/PayID/Bank Transfer/现金）
- **THEN** 该按钮高亮为选中状态

### Requirement: 社交登录弹窗
系统 SHALL 提供登录弹窗，包含 Apple/Google/微信/手机号 四种登录方式按钮。

#### Scenario: 打开登录弹窗
- **WHEN** 用户点击导航栏"登录"
- **THEN** 居中弹出登录弹窗，背景半透明遮罩

### Requirement: 订单查询
系统 SHALL 提供客户自助查单功能。

#### Scenario: 通过订单号+手机号查询
- **WHEN** 用户输入订单号和手机号
- **THEN** 调用 `GET /api/orders/lookup` 显示订单状态、菜单、配送信息

#### Scenario: 通过手机号查看所有订单
- **WHEN** 用户登录后（手机号）
- **THEN** 调用 `GET /api/orders/mine` 显示该手机号下所有订单摘要

### Requirement: 4 列页脚
系统 SHALL 渲染 4 列 Footer（品牌介绍/套餐/服务/联系），底部版权行含 "Made with ❤ in Burwood"。

#### Scenario: 页脚展示
- **WHEN** 用户滚动到页面底部
- **THEN** 显示 4 列布局的页脚信息

### Requirement: 移动端适配
系统 SHALL 实现 Mobile First 响应式设计。

#### Scenario: 手机端 Hero 堆叠
- **WHEN** 屏幕宽度 ≤ 734px
- **THEN** Hero 改为上下堆叠（文字在上、图片在下），导航隐藏 nav-links

### Requirement: CSS 设计体系
系统 SHALL 采用 webapp2 的设计 token：`--blue:#0A84FF`、`--warm:#D94A2B`、SF Pro 字体栈、圆角体系（`--r-sm:10px` 到 `--r-xl:28px`）、阴影体系 4 级。

#### Scenario: 设计一致性
- **WHEN** 渲染任意组件
- **THEN** 使用 CSS 变量而非硬编码颜色值

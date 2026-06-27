# Tasks — ui-clone-apple-style

## Group 1: 设计系统基础 (design-tokens)

- [x] 1.1 重写 `frontend/src/styles/variables.css`：替换为 webapp3 的完整 CSS 变量体系（品牌色 `--brand`、模块色 `--c-*`、灰阶 `--gray-*`、阴影 `--shadow-*`、圆角 `--r-*`、缓动 `--ease-*`、字体 `--font-sans`、导航高度 `--nav-h`）
- [x] 1.2 重写 `frontend/src/styles/base.css`：更新全局 reset（`-webkit-tap-highlight-color`、`scroll-padding-top`、`letter-spacing`、`-webkit-text-size-adjust`）、更新 `a`/`button`/`input`/`img` reset、更新 `.container` 为 `max-width: 1080px; padding: 0 20px`、更新 `.section` 为 `padding: 64px 0`、添加 `.section-soft { background: var(--bg-soft) }`、更新 `.btn-primary` / `.btn-secondary` 为 webapp3 样式
- [x] 1.3 重写 `frontend/src/styles/animations.css`：更新 `.reveal` 为 webapp3 样式（`.in` 类替换 `.visible`）、添加 `@keyframes fadeUp` / `heroGlow` / `livePulse` / `spin` / `addressSelectedIn` 动画、添加 Toast 样式（`.toast` / `.toast.show` / `.toast.ok` / `.toast.err`）
- [x] 1.4 在 `index.html` 中添加 Google Fonts（Inter + Noto Sans SC 权重 300-800）和 FontAwesome 6.5 CDN 链接

## Group 2: 导航栏 (nav-apple)

- [x] 2.1 重写 `CapsuleNav.vue` 模板：改为全宽固定顶栏（`.nav > .nav-inner`），左侧品牌（logo 图片 + "饭师傅" + 小字"小饭桌"），右侧桌面链接行（套餐/菜单/关于我们/配送范围/常见问题 + 用户图标 + "立即预约" CTA），移动端汉堡按钮
- [x] 2.2 添加移动端菜单面板：`.mobile-menu` 组件（从顶部下拉），包含所有导航链接 + "立即预约" 高亮项，汉堡点击切换 `.open` 类
- [x] 2.3 重写 `CapsuleNav.vue` 样式：毛玻璃背景 `rgba(255,255,255,0.72) + backdrop-filter`，桌面 64px 高、移动端 56px，pill 形链接 hover 效果，CTA 黑底 hover 品牌色，汉堡按钮样式
- [x] 2.4 实现滚动锚点功能：`.js-scroll` 链接点击 `scrollIntoView({ behavior: 'smooth' })`，移动端点击后自动关闭菜单

## Group 3: Hero 首屏 (hero-apple)

- [x] 3.1 重写 `HeroSection.vue` 模板：改为单列全屏布局（`.hero > .hero-bg-orb + .hero-bg-orb-2 + .hero-inner`），内容包含 eyebrow 标签（位置 + 营业灯）、双行大标题（第二行渐变色）、副标题、CTA 按钮行、三个底部徽章
- [x] 3.2 重写 `HeroSection.vue` 样式：全屏 `min-height: 100svh`、渐变背景 `#FFF8F5 → #FFFFFF → #FAFAFB`、光晕动画 `heroGlow`、左下角排版 `justify-content: flex-end`、eyebrow 毛玻璃 pill、标题 `clamp(40px, 13vw, 88px)` + 渐变 `background-clip: text`、按钮样式、徽章行样式
- [x] 3.3 实现营业状态灯逻辑：根据当前时间判断营业状态（`.live-dot` 绿色脉冲 or `.closed` 灰色），更新 `.live-text` 文字

## Group 4: 价值卖点 (values-section)

- [x] 4.1 重写 `UspGrid.vue` 模板：改为 `.section > .container`，section header（eyebrow + title + sub），6 个 `.value-card` 卡片（v-kitchen / v-fss / v-health / v-extra / v-cutoff / v-delivery），每个卡片包含渐变图标 + h3 + p + tag
- [x] 4.2 重写 `UspGrid.vue` 样式：`.values-grid` 响应式网格（1/2/3 列）、`.value-card` 白底 hover 效果、`.value-icon` 52×52 渐变圆角、各模块色调（`.v-kitchen` 绿 / `.v-fss` 蓝 / `.v-health` 橙 / `.v-extra` 品牌色 / `.v-cutoff` 红 / `.v-delivery` 紫）、`.value-tag` pill 标签
- [x] 4.3 为每个 `.value-card` 添加 `reveal` 类和 IntersectionObserver 联动

## Group 5: 套餐卡片 (plans-apple)

- [x] 5.1 重写 `PlanCard.vue` 模板（或重构为 HomeView 内的套餐 section）：section header 居中、`.plans-grid` 两栏、基础周卡（`.plan-card.plan-basic`）+ 月卡（`.plan-card.plan-month`），每个卡片包含 en-label / badge / icon / name / desc / price / savings / features / cta
- [x] 5.2 重写套餐卡片样式：基础周卡蓝色调（渐变底、蓝价格、BASIC 标签、蓝 CTA）、月卡黑金风（黑渐变底、金色条、金渐变文字/价格/CTA、PREMIUM 标签、推荐角标、radial-gradient 光效）、顶部 6px 色条 `::before`、hover/active 动画
- [x] 5.3 添加底部兑换码提示文字

## Group 6: 菜单模块 (menu-apple)

- [x] 6.1 重写 `MenuTabs.vue` 模板：section header（eyebrow + title + sub）、iOS 分段 Tab 控件（`.menu-tabs` + `.menu-tab` + `.menu-tab-indicator`）、菜单面板（`.menu-panel` + `.menu-days` 5 天卡片 + `.menu-note` 说明）
- [x] 6.2 重写 `MenuTabs.vue` 样式：Tab 控件 pill 形灰底 + 白色滑动指示器 + spring 过渡、`.menu-day` 卡片粉红色 label + 圆点菜品列表 + side 灰色样式、`.menu-note` 粉色底提示条、响应式 1/2/5 列网格
- [x] 6.3 实现 Tab 指示器滑动逻辑：JS 计算活跃 tab 的宽度和位置，动态设置 `.menu-tab-indicator` 的 `transform` 和 `width`

## Group 7: 关于我们 (about-apple)

- [x] 7.1 重写 `BrandSection.vue` 模板：section header、`.about-grid` 双栏（大卡片 `.about-card.large` 深色底 + 统计网格，两个小卡片 FSS/低油低盐）
- [x] 7.2 重写 `BrandSection.vue` 样式：`.about-card.large` 深色渐变 + 白色文字 + 统计数字品牌橙色、小卡片白底 + 渐变图标、`.about-grid` 响应式 1 列 → 1.4:1 双栏
- [x] 7.3 可删除或隐藏 `FssSafetySection.vue`（其内容已合并到 about-apple 中）

## Group 8: 配送范围 (delivery-apple)

- [x] 8.1 重写 `DeliveryArea.vue` 模板：section header（紫色 eyebrow）、`.delivery-card` 紫色渐变卡片、`.suburb-check` 输入+按钮、`.suburb-result` 查询结果、`.suburbs-list` pill 列表
- [x] 8.2 重写 `DeliveryArea.vue` 样式：紫色渐变卡片 + 输入框 focus 紫色边框 + 紫色按钮 + 成功/失败结果色 + pill 列表
- [x] 8.3 保留现有配送查询逻辑（Postcode 匹配），只更新模板和样式

## Group 9: FAQ 手风琴 (faq-accordion)

- [x] 9.1 新建或重写 FAQ 组件（可在 HomeView 中直接实现）：`.faq-list > .faq-item`，每个 item 包含 `.faq-q`（问题 + chevron 图标）和 `.faq-a`（答案），6 个 FAQ 条目
- [x] 9.2 实现 FAQ 样式：白色卡片 + 灰边框 + hover 阴影、chevron 旋转 180° 动画 + 品牌色、`.faq-a` max-height 过渡展开/收起
- [x] 9.3 实现 FAQ 交互逻辑：点击切换 `.open` 类，可选实现互斥展开（点击新项自动关闭旧项）

## Group 10: Footer (footer-apple)

- [x] 10.1 重写 `SiteFooter.vue` 模板：`.footer > .container > .footer-grid`（4 列：品牌列 / 套餐列 / 服务列 / 联系列）+ `.footer-bottom` 版权
- [x] 10.2 重写 `SiteFooter.vue` 样式：深色背景 #1D1D1F、灰色文字 #A1A1A6、品牌 logo 白底圆角、列标题白色 14px、链接 hover 变白、版权分割线 + 12px 灰色
- [x] 10.3 实现微信号复制功能（`.copy-wechat-btn` 点击复制到剪贴板）

## Group 11: 全局交互与整合 (global-interactions)

- [x] 11.1 实现 Reveal 滚动动画：在 HomeView 或 App.vue 的 `onMounted` 中初始化 IntersectionObserver，观察所有 `.reveal` 元素，进入视口时添加 `.in` 类
- [x] 11.2 实现 Toast 组件或全局 toast 函数：支持 ok/err/default 三种状态，自动 3 秒消失
- [x] 11.3 更新 `HomeView.vue`：按正确顺序排列组件（Nav → Hero → Values → Plans → Menu → About → Delivery → FAQ → Footer），移除已废弃的 HowSteps/ScrollProgress/MobileTabBar/RedeemSection，添加 section id 锚点
- [x] 11.4 验证 Element Plus 后台样式不受影响：确认新全局变量不与后台 admin 页面冲突

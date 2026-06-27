## Why

当前 webapp 前台视觉已经过多次迭代，但与 webapp3 的 Apple/iOS 风格设计系统存在明显差距。webapp3 具有更精致的色彩体系（模块独立色调）、更大胆的排版（超大标题、渐变文字）、更完善的移动端体验（全屏 Hero、手机导航、FAQ 手风琴）和更丰富的交互细节（徽章、动画、毛玻璃）。本次变更将 webapp 前台 UI 全面对齐 webapp3 的视觉风格，仅复刻前台样式，不涉及后台和业务逻辑。

## What Changes

**设计系统层**
- CSS 变量体系重写：引入品牌色（`--brand: #E85A3C`）、模块主题色（plan-basic 蓝、plan-month 黑金、kitchen 绿、fss 蓝、health 橙、delivery 紫、menu 粉红）、iOS 系统灰阶、阴影层级、圆角体系
- 字体改为 SF Pro / PingFang SC / Noto Sans SC 系统字体栈
- 动效缓动函数（ease-spring、ease-out）

**导航栏**
- 改为顶部全宽固定导航（非胶囊浮动），毛玻璃背景 `rgba(255,255,255,0.72) + backdrop-filter`
- 移动端：汉堡菜单 + 从顶部下拉的全宽菜单面板
- 桌面端：水平链接 + 右侧 CTA 按钮

**Hero 首屏**
- 全屏高度（100svh），左下角排版而非居中两栏
- 大标题分两行，第二行渐变色（品牌橙到金色）
- 背景：渐变底色 + 两个动态光晕（radial-gradient 缓慢呼吸动画）
- 三个小徽章（FSS/商业厨房/低油低盐）带彩色圆形图标
- 营业状态指示灯（绿色脉冲动画）

**"为什么选择饭师傅"模块**
- 6 个独立色调卡片（kitchen绿、fss蓝、health橙、delivery紫、cutoff红、brand橙）
- 每个卡片带渐变图标、英文标签 tag
- 3 列网格布局

**套餐卡片**
- 基础周计划：蓝色调渐变背景 + 蓝色价格 + 左上角 BASIC 标签
- 省心月卡：黑金高级感（黑色渐变 + 金色光芒 + 金色文字/按钮）+ PREMIUM 标签 + 推荐角标
- 顶部 6px 色条、hover 上浮 + 边框高亮

**菜单模块**
- Tab 切换器：iOS 分段控件样式（pill 形背景 + 滑动指示器）
- 5 天网格卡片，粉红色调 day label
- 底部菜单说明提示条

**关于我们模块**
- 左大右小双栏布局
- 大卡片：深色渐变底 + 4 个统计数字
- 小卡片：FSS 蓝图标 + 低油低盐橙图标

**配送范围模块**
- 紫色渐变背景卡片
- Postcode 输入 + 检查按钮
- 已覆盖区域 pill 标签列表

**FAQ 模块**
- 手风琴展开/收起，chevron 旋转动画
- 白色卡片样式，hover 阴影

**Footer**
- 深色底（#1D1D1F），4 列网格
- 品牌 logo + 链接列 + 联系方式

**全局交互**
- Reveal 滚动入场动画
- Toast 提示条（成功绿/错误红/默认黑）
- 平滑滚动 + 锚点偏移

## Capabilities

### New Capabilities
- `design-tokens`: CSS 设计变量体系重写（品牌色、模块色、灰阶、阴影、圆角、字体、动效）
- `nav-apple`: 导航栏改为 Apple 风格全宽固定导航 + 移动端汉堡菜单
- `hero-apple`: Hero 首屏改为全屏左下排版 + 渐变标题 + 光晕背景 + 徽章
- `values-section`: "为什么选择饭师傅"改为 6 卡片独立色调布局
- `plans-apple`: 套餐卡片改为 Apple 风格（蓝色周卡 + 黑金月卡 + 色条 + 标签）
- `menu-apple`: 菜单模块改为 iOS 分段 Tab + 粉红色调卡片
- `about-apple`: 关于我们改为左大右小双栏 + 深色统计卡
- `delivery-apple`: 配送范围改为紫色渐变卡片 + pill 列表
- `faq-accordion`: FAQ 改为手风琴展开/收起样式
- `footer-apple`: Footer 改为深色 4 列网格
- `global-interactions`: Reveal 动画、Toast、平滑滚动

### Modified Capabilities
_(无修改现有 spec 级需求)_

## Impact

- **前端**: 几乎所有首页组件的模板和样式需要重写（HeroSection、CapsuleNav、UspGrid、PlanCard、MenuTabs、BrandSection、DeliveryArea、FssSafetySection、SiteFooter），新增全局 CSS 变量文件
- **后端**: 无变更
- **数据库**: 无变更
- **依赖**: 新增 FontAwesome CDN（如未引入），无 npm 新依赖

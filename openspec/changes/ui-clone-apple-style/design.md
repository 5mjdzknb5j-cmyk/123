## Context

webapp 前台使用 Vue 3 + Vite + Element Plus（后台）+ 自定义 CSS。当前样式基于黑白灰主题，已有组件化结构。webapp3 是一个 Hono SSR 项目，使用单一 `style.css` 实现全站 Apple/iOS 风格。本次需要将 webapp3 的视觉风格移植到 webapp 的 Vue 组件中，保留 webapp 的组件结构和业务逻辑。

## Goals / Non-Goals

**Goals:**
- 前台所有模块的视觉效果与 webapp3 完全一致
- 保留 webapp 的 Vue 组件结构、Pinia stores、路由、API 调用
- 移动端优先的响应式设计
- 引入 webapp3 的完整 CSS 设计变量体系

**Non-Goals:**
- 不改变后台管理界面
- 不改变业务逻辑、API 调用、数据流
- 不迁移到 webapp3 的技术栈（Hono/SSR）
- 不改变路由结构

## Decisions

### D1: CSS 变量注入方式
**选择**: 在 `assets/main.css`（或全局样式文件）中重写 `:root` CSS 变量，替换现有的设计 token
**理由**: webapp3 的所有视觉效果都依赖 CSS 变量，直接复刻变量体系最高效

### D2: FontAwesome 图标
**选择**: 通过 CDN 引入 FontAwesome 6.5（webapp3 已使用），同时保留现有的内联 SVG 图标
**理由**: webapp3 大量使用 FontAwesome 图标类名，引入 CDN 比逐个替换为 SVG 更快

### D3: 导航栏架构
**选择**: 重写 CapsuleNav.vue 为全宽固定导航 + 独立的移动端菜单面板
**理由**: webapp3 的导航风格与当前胶囊浮动导航完全不同，无法通过微调实现

### D4: Hero 布局
**选择**: 重写 HeroSection.vue 为单列左对齐全屏布局，移除右侧卡片
**理由**: webapp3 的 Hero 是全屏高度 + 左下角排版，与当前双栏布局完全不同

### D5: 组件 scoped CSS vs 全局 CSS
**选择**: 每个组件使用 `<style scoped>` 重写样式，全局变量放在 `assets/apple-design.css`
**理由**: 保持 Vue 组件封装性，同时共享设计 token

## Risks / Trade-offs

- **[样式冲突]** → 新全局变量可能与 Element Plus 后台冲突 → 后台页面使用独立 CSS 作用域
- **[工作量大]** → 几乎每个前台组件都需要重写模板和样式 → 按模块逐一实施
- **[FontAwesome 包体积]** → CDN 加载完整 FA 可能影响首屏 → 使用 preconnect + 异步加载

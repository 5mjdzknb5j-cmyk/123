## Context

现有 admin 配送清单 (`GET /api/admin/delivery`) 返回订单子集字段 (姓名、电话、地址、配送备注、放餐照片、状态等)，按 suburb 和姓名排序。无配送员角色、无路线分组。

## Goals / Non-Goals

**Goals:**
- 配送员可在手机浏览器查看今日配送任务
- 管理员可将订单分组到路线 A/B/C 并分配给配送员
- 配送员可更新每站配送状态
- 放餐照片可点击放大查看

**Non-Goals:**
- 不做原生 App (PWA/移动网页即可)
- 不做实时 GPS 追踪
- 不做自动路线优化 (由 Zeo 外部完成)
- 不做配送员端的订单修改功能

## Decisions

### 1. 配送员认证方式

**选择**: 简单的手机号 + 密码登录，使用独立的 JWT token (不复用 admin token 或 user token)。

**理由**: 配送员是有限的内部人员 (1-3 人)，不需要复杂的认证流程。独立 token 保证权限隔离。

### 2. 路线分组实现

**选择**: 在 Order 模型新增 `route_group` (String, nullable, e.g. "A"/"B"/"C") 和 `stop_order` (Integer, nullable) 字段。管理员在后台配送管理页面手动分配路线和排序。

**理由**: 简单直接，admin 手动分组后配送员看到的就是排好序的任务列表。后期可接入 Zeo 自动化。

### 3. 配送员端页面架构

**选择**: 独立的前端路由 `/driver`，不使用 admin layout。页面移动端优先，卡片列表布局。

页面结构:
- 顶部: 配送员姓名 + 今日日期 + 路线标识
- 任务列表: 卡片流，每卡显示站号 + 姓名 + 电话(tel: 链接) + 地址 + 备注 + 照片缩略图 + 菜品 + 状态按钮
- 照片: 点击缩略图弹出 lightbox 全屏查看

### 4. Zeo 导出

**选择**: admin 配送管理页面新增"导出 CSV"按钮，导出字段使用 street_address + unit_number + suburb + postcode + state (结构化地址)。不导出照片 URL。

## Risks / Trade-offs

- **[权衡] 手动路线分组效率低 → 后期可接入 Zeo API 自动化
- **[风险] 配送员手机浏览器兼容性 → 使用简单 HTML/CSS，避免复杂动画
- **[权衡] 照片放大使用简单 lightbox 而非专业图片查看器 → 够用且零依赖

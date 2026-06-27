## Context

当前 `OrderModal.vue` 实现了 3 步流程 (套餐→配送→支付) + 成功页 + Stripe 嵌入页。地址为手动输入 (suburb + address 两个文本框)。Order 模型存储 `suburb` 和 `address` 两个字符串字段。后端 `OrderCreateRequest` schema 验证基础字段。

前端使用 Vue 3 Composition API，组件间通过 props/emits 和 Pinia store 通信。

## Goals / Non-Goals

**Goals:**
- 将下单流程从 3 步扩展到 10 步，每步聚焦一个关注点
- 接入 Google Places Autocomplete API 实现地址搜索选择
- 后端存储完整解析后的地址字段 (street, suburb, postcode, state, country)
- 饮品选择落入订单数据
- 手机号支持澳洲格式

**Non-Goals:**
- 不改变 Stripe 支付逻辑 (已在 stripe-payment change 中完成)
- 不实现地址的地图可视化
- 不做地址坐标存储 (Zeo 导出只需文本地址)
- 不改变 admin 后台下单管理界面 (仅在显示时新增字段展示)

## Decisions

### 1. Google Places API 集成方式: 前端直调 vs 后端代理

**选择**: 前端直接加载 Google Maps JavaScript API (Places Library)，使用 `Autocomplete` widget。

**理由**: Google Places Autocomplete 设计为前端 JS widget，直接在浏览器中使用体验最好 (实时输入联想)。API Key 通过 HTTP referrer 限制安全性。后端代理会增加延迟且 Google 的 JS widget 功能更完整。

**配置**: `VITE_GOOGLE_PLACES_API_KEY` 环境变量在前端 `.env` 中配置，构建时注入。Key 在 Google Cloud Console 中限制为特定域名 referrer。

### 2. 地址解析后的存储结构

**选择**: Order 模型保留原 `suburb` + `address` 字段 (向后兼容)，新增 `street_address`, `unit_number`, `postcode`, `state`, `country` 字段。`address` 字段存储完整格式化地址 (用于显示)，新增字段用于 Zeo 导出和精确匹配。

**理由**: 向后兼容旧数据。新字段支持结构化导出。

### 3. 10 步流程的 UI 展示: 全部显示 vs 分组

**选择**: 步骤条显示 4 个主分组 (套餐 → 信息 → 配送 → 支付)，每个分组包含 2-3 个子步骤。用户看到的是 4 个大步骤，内部细分为 10 个小步骤。

**理由**: 10 个步骤全显示在步骤条上太拥挤。分组让用户感知流程更简洁，同时每步依然只聚焦一个关注点。

分组映射:
- 套餐: Step 1 (选套餐) + Step 2 (选配送周)
- 信息: Step 3 (联系信息)
- 配送: Step 4 (地址搜索) + Step 5 (补充门牌) + Step 6 (配送备注) + Step 7 (放餐照片) + Step 8 (饮品选择)
- 支付: Step 9 (支付) + Step 10 (成功页)

### 4. 饮品选择实现

**选择**: 前端 radio 按钮组，后端 Order 新增 `drink_choice` 字段 (enum: "water", "soup", "any")。

选项: 默认水/饮品、换汤、无所谓。

### 5. 手机号验证规则

**选择**: 前端 + 后端双重验证。支持格式:
- 11 位中国手机号 (1 开头)
- 10 位澳洲手机号 (04 开头)
- +61 开头的澳洲国际格式
- 允许空格和连字符作为分隔符

**正则**: `/^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$/` (简化版，覆盖 AU + CN)

## Risks / Trade-offs

- **[风险] Google Places API 计费**: 每次 Autocomplete session 约 $0.017 → 低使用量阶段成本可控；可设置 billing alert
- **[风险] 地址搜不到**: 部分新建公寓或偏远地址可能搜不到 → 引导用户联系微信客服 fanshifu2026
- **[权衡] 10 步流程可能让用户觉得步骤太多 → 通过分组展示和自动跳过已填步骤缓解
- **[权衡] 保留旧 address 字段同时新增结构化字段导致部分数据冗余 → 可接受，优先兼容性

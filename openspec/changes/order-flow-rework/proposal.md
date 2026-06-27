## Why

当前下单流程只有 3 步 (套餐→配送→支付)，存在以下问题：(1) 地址纯手动输入，容易出错且无法标准化导出到 Zeo 路线规划；(2) 配送备注为选填，配送员经常找不到放餐位置；(3) 缺少饮品/汤选择；(4) 联系信息不完整 (缺少邮箱必填)；(5) 手机号验证不支持澳洲格式。需要将流程扩展为 10 步，接入 Google Places 地址搜索，并强化必填字段验证。

## What Changes

- **下单流程扩展为 10 步**: Step 1 选套餐 → Step 2 选配送周 → Step 3 联系信息 → Step 4 地址搜索选择 → Step 5 补充门牌 → Step 6 配送备注(必填) → Step 7 放餐照片 → Step 8 饮品选择 → Step 9 支付 → Step 10 成功页
- **接入 Google Places Autocomplete**: 地址必须通过搜索候选项选择，系统自动解析 Street Address / Suburb / Postcode / State / Country
- **新增 Unit/Apartment 补充字段**: 地址选择后用户可补充 Unit / Level / Apartment 号
- **配送备注改为必填**: 带有明确占位提示和错误提示
- **新增饮品选择**: 水/饮品(默认)、换汤、无所谓
- **联系信息增强**: 邮箱和微信号改为必填；手机号支持 +61 / 10-11 位澳洲格式
- **订单成功页增强**: 显示保存加热说明、微信客服入口
- **后端 Order 模型扩展**: 新增 email, unit_number, street_address, postcode, state, country, drink_choice 字段

## Capabilities

### New Capabilities
- `address-search`: Google Places Autocomplete 地址搜索、选择与自动解析
- `ten-step-order-flow`: 10 步下单流程定义与步骤导航
- `drink-choice`: 订单饮品/汤选择功能
- `au-phone-validation`: 澳洲手机号格式验证 (+61 / 10-11 位)

### Modified Capabilities

## Impact

- **前端**: `OrderModal.vue` 大幅重构，新增 `AddressSearch.vue` 组件
- **后端**: `models/order.py` 新增字段，`schemas/public.py` 更新校验，`routers/public.py` 更新创建逻辑
- **数据库**: 需要迁移脚本添加新字段
- **新依赖**: 前端需引入 Google Places API (JS SDK)；后端新增 `GOOGLE_PLACES_API_KEY` 配置
- **配置**: `config.py` 新增 Google Places API Key

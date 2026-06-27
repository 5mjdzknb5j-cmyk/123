## 1. 数据模型 & 迁移

- [x] 1.1 新建 `models/user_address.py`：`UserAddress` 模型（id, user_id, label, suburb, address, is_default, created_at）
- [x] 1.2 `models/__init__.py` 导出 `UserAddress`
- [x] 1.3 `models/order.py` 新增 `pause_from` (String 10) 和 `pause_to` (String 10) 字段
- [x] 1.4 创建 SQL 迁移脚本 `migrations/004_user_self_service.sql`

## 2. 后端地址管理 API

- [x] 2.1 `routers/auth.py` 新增 `GET /api/auth/addresses`：返回当前用户的地址列表
- [x] 2.2 `routers/auth.py` 新增 `POST /api/auth/addresses`：创建新地址
- [x] 2.3 `routers/auth.py` 新增 `PUT /api/auth/addresses/{id}`：修改地址
- [x] 2.4 `routers/auth.py` 新增 `DELETE /api/auth/addresses/{id}`：删除地址
- [x] 2.5 `routers/auth.py` 新增 `PATCH /api/auth/addresses/{id}/default`：设为默认地址

## 3. 后端订单自助 API

- [x] 3.1 `routers/auth.py` 新增 `POST /api/auth/orders/{order_no}/pause`：设置暂停日期
- [x] 3.2 `routers/auth.py` 新增 `DELETE /api/auth/orders/{order_no}/pause`：取消暂停
- [x] 3.3 `routers/auth.py` 新增 `PATCH /api/auth/orders/{order_no}/address`：修改订单地址
- [x] 3.4 修改 `routers/admin.py` 的 `delivery_list`：排除暂停期内的订单

## 4. 前端地址管理 & 忌口

- [x] 4.1 `api/userAuth.ts` 新增地址管理 API 调用
- [x] 4.2 `MyProfileView.vue` 新增地址管理区块（列表、新增、编辑、删除、设默认）
- [x] 4.3 `MyProfileView.vue` 新增忌口备注编辑区块

## 5. 前端订单自助

- [x] 5.1 `api/userAuth.ts` 新增暂停/改地址 API 调用
- [x] 5.2 `MyOrdersView.vue` 对 submitted/confirmed 订单显示"暂停配送"和"修改地址"按钮
- [x] 5.3 暂停弹窗：选择暂停日期范围
- [x] 5.4 修改地址弹窗：从已有地址选择或手动输入

## 6. 下单自动填充

- [x] 6.1 `OrderModal.vue` 步骤2：已登录用户自动填充默认地址和忌口备注
- [x] 6.2 `OrderModal.vue` 步骤2：已登录用户显示地址选择下拉

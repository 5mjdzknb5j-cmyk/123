## ADDED Requirements

### Requirement: 首页文案可配置
后台 SHALL 支持编辑以下首页内容：主标题、副标题、按钮文字、首页标签、关于我们文案、为什么选择我们模块（商业厨房说明、FSS 说明、低油低盐说明）。前台动态加载这些内容。

#### Scenario: 管理员修改主标题
- **WHEN** 管理员在内容管理页面修改首页主标题
- **THEN** 前台首页 Hero 区域显示更新后的主标题

#### Scenario: 前台加载可配置内容
- **WHEN** 用户访问首页
- **THEN** 首页文案从 API 动态获取，非硬编码

### Requirement: 联系方式可配置
后台 SHALL 支持编辑：微信号、WhatsApp 号码、邮箱。所有前台展示联系方式的地方（导航栏、Footer、配送查询、联系我们模块）SHALL 从同一数据源读取。

#### Scenario: 管理员更新微信号
- **WHEN** 管理员修改微信号为新号码
- **THEN** 前台导航栏、Footer、联系我们、配送查询模块全部显示新微信号

### Requirement: 套餐信息可配置
后台 SHALL 支持编辑套餐：名称、价格、原价、节省金额、包含内容、餐数说明、配送日说明、按钮文字、是否上架、是否推荐、是否支持暂停。

#### Scenario: 管理员修改套餐价格
- **WHEN** 管理员将基础周计划价格从 $140 改为 $150
- **THEN** 前台套餐卡片显示新价格 $150

### Requirement: 菜单内容可配置
后台 SHALL 支持编辑每日菜单：菜品名称、菜品图片、汤/饮品、是否配饭、辣度、荤素标签、是否显示、是否开放预约。

#### Scenario: 管理员发布下周菜单
- **WHEN** 管理员编辑并发布下周菜单
- **THEN** 前台下周菜单模块显示已发布的内容

### Requirement: 配送区域可配置
后台 SHALL 支持管理配送区域：suburb、postcode、是否开放配送、备注、排序、不在范围时显示的客服信息。

#### Scenario: 管理员新增配送区域
- **WHEN** 管理员添加新的 suburb 和 postcode
- **THEN** 前台配送查询可以匹配到该区域

### Requirement: FAQ 可配置
后台 SHALL 支持编辑 FAQ 问答内容，前台 FAQ 模块动态加载。

#### Scenario: 管理员编辑 FAQ
- **WHEN** 管理员修改 FAQ 内容
- **THEN** 前台 FAQ 模块显示更新后的问答

### Requirement: Footer 内容可配置
后台 SHALL 支持编辑 Footer 文案、联系方式、版权信息等。

#### Scenario: 管理员修改 Footer
- **WHEN** 管理员编辑 Footer 版权文案
- **THEN** 前台页面底部显示更新后的 Footer 内容

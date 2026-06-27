## ADDED Requirements

### Requirement: Navigation contact dropdown
CapsuleNav SHALL include a "联系我们" dropdown with two actions: copy WeChat ID to clipboard, and open WhatsApp link.

#### Scenario: User copies WeChat ID
- **WHEN** user clicks "联系我们" and then clicks the WeChat option
- **THEN** system copies the configured WeChat ID to clipboard and shows a success toast "已复制微信号"

#### Scenario: User opens WhatsApp
- **WHEN** user clicks "联系我们" and then clicks the WhatsApp option
- **THEN** system opens WhatsApp chat link in a new tab

#### Scenario: Mobile menu shows contact
- **WHEN** mobile menu is open
- **THEN** contact options (WeChat copy + WhatsApp) SHALL appear inline in the mobile menu

### Requirement: Navigation order lookup entry
CapsuleNav SHALL include a "查询订单" link that navigates to the order lookup page.

#### Scenario: User clicks order lookup in nav
- **WHEN** user clicks "查询订单" in navigation
- **THEN** system navigates to `/order-lookup`

#### Scenario: Mobile menu shows order lookup
- **WHEN** mobile menu is open
- **THEN** "查询订单" link SHALL appear in the mobile menu

### Requirement: Order lookup timeline
OrderLookupView SHALL display order status as a visual timeline showing each status transition.

#### Scenario: Order found with status timeline
- **WHEN** user searches by order number and phone, and order exists
- **THEN** system displays order details with a vertical timeline showing status progression (submitted → confirmed → delivering → completed)

#### Scenario: Order not found
- **WHEN** user searches and order does not exist
- **THEN** system shows "未找到订单" message

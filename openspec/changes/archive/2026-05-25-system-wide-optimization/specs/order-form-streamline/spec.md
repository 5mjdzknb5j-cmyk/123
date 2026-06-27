## ADDED Requirements

### Requirement: Remove email field from order form
OrderModal Step 2 SHALL NOT display an email input field. Backend SHALL retrieve email from the authenticated user's profile.

#### Scenario: Logged-in user places order
- **WHEN** user reaches Step 2
- **THEN** email field is not shown; backend uses user's email from token

### Requirement: Remove unit number field
OrderModal Step 2 SHALL NOT display a separate unit number field. Unit/apt info SHALL be included in the address field or delivery note.

#### Scenario: User fills address
- **WHEN** user enters address in Step 2
- **THEN** no separate "门牌号/单元号" field is displayed; address search result includes full address

### Requirement: WeChat nickname is required
OrderModal Step 2 SHALL display a WeChat nickname field marked as required. Order submission SHALL fail validation if wechat is empty.

#### Scenario: User submits without WeChat
- **WHEN** user clicks next without filling WeChat field
- **THEN** system shows validation error "请填写微信昵称" and prevents advancement

#### Scenario: User fills WeChat
- **WHEN** user fills WeChat field and other required fields
- **THEN** system allows advancement to Step 3

### Requirement: Auto-fill from user profile
OrderModal SHALL auto-fill customer_name, phone, wechat, address, and delivery_note from the logged-in user's saved profile when opening the form.

#### Scenario: Logged-in user with saved info opens order
- **WHEN** logged-in user opens OrderModal and has profile data
- **THEN** name, phone, wechat, address fields are pre-filled with saved values

#### Scenario: User with no saved info
- **WHEN** logged-in user has empty profile fields
- **THEN** fields remain empty for manual input

### Requirement: Save info after order
Backend SHALL update the user's profile (name, phone, wechat, suburb, address, default_note, default_placement_image) after successful order creation.

#### Scenario: First-time order saves profile
- **WHEN** order is created successfully
- **THEN** user's profile is updated with the order's contact and delivery info

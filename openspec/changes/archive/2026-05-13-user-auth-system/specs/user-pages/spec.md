## ADDED Requirements

### Requirement: My Orders page
The system SHALL provide a "我的订单" page at `/my/orders` that displays the authenticated user's order history. Access MUST require user login.

#### Scenario: Authenticated user views orders
- **WHEN** an authenticated user navigates to `/my/orders`
- **THEN** system fetches orders via `GET /api/auth/orders` (using user JWT, not phone query param) and displays a list showing order_no, plan_name, cycle_name, amount, status, and created_at

#### Scenario: Unauthenticated user visits /my/orders
- **WHEN** an unauthenticated user navigates to `/my/orders`
- **THEN** the router guard opens the LoginModal instead of showing the page; after login, user is redirected to `/my/orders`

#### Scenario: No orders
- **WHEN** an authenticated user has no orders
- **THEN** system displays an empty state with message "暂无订单" and a button linking to the plans section

### Requirement: My Profile page
The system SHALL provide a "我的资料" page at `/my/profile` that allows the authenticated user to view and edit their profile.

#### Scenario: View profile
- **WHEN** an authenticated user navigates to `/my/profile`
- **THEN** system displays the user's name, phone, email, suburb, address, and default delivery note in a form

#### Scenario: Edit and save profile
- **WHEN** user modifies fields and clicks "保存"
- **THEN** system sends `PUT /api/auth/me` with updated fields and shows a success notification

#### Scenario: Unauthenticated user visits /my/profile
- **WHEN** an unauthenticated user navigates to `/my/profile`
- **THEN** the router guard opens the LoginModal

### Requirement: CapsuleNav login state display
The CapsuleNav component SHALL show different content based on user login state.

#### Scenario: Not logged in
- **WHEN** user is not logged in
- **THEN** CapsuleNav shows a "登录" button that opens the LoginModal

#### Scenario: Logged in
- **WHEN** user is logged in
- **THEN** CapsuleNav shows the user's name or phone number and a dropdown menu with "我的订单", "我的资料", and "退出登录" options

#### Scenario: Logout from nav
- **WHEN** user clicks "退出登录" in the dropdown
- **THEN** system clears the user session and CapsuleNav reverts to showing the "登录" button

### Requirement: LoginModal remove WeChat button
The LoginModal SHALL NOT display the WeChat login button.

#### Scenario: LoginModal buttons
- **WHEN** LoginModal is opened
- **THEN** it shows Apple login, Google login, and SMS login options — but NOT WeChat login

### Requirement: User orders API endpoint
The system SHALL provide `GET /api/auth/orders` that returns the authenticated user's orders, replacing the current phone-based `GET /api/orders/mine` for logged-in users.

#### Scenario: Fetch user orders
- **WHEN** an authenticated user sends `GET /api/auth/orders`
- **THEN** system queries orders by the user's phone from the JWT-identified User record and returns the order list

#### Scenario: Order list fields
- **WHEN** orders are returned
- **THEN** each order includes: order_no, plan_name, cycle_name, cycle_start, cycle_end, amount, pay_status, pay_method, status, created_at

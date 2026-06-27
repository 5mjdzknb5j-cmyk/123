## ADDED Requirements

### Requirement: Mobile bottom tab navigation bar
On screens <=768px, the application SHALL display a fixed bottom tab navigation bar with 5 tabs: 首页, 菜单, 预约, 客服, 我的. The tab bar SHALL be hidden on desktop screens (>768px).

#### Scenario: Tab bar visible on mobile
- **WHEN** the viewport width is <=768px
- **THEN** a fixed bottom tab bar SHALL be visible with 5 labeled icons
- **AND** the main content area SHALL have sufficient bottom padding to avoid being obscured

#### Scenario: Tab bar hidden on desktop
- **WHEN** the viewport width is >768px
- **THEN** the bottom tab bar SHALL NOT be visible

### Requirement: Tab navigation targets
The 5 tabs SHALL navigate to: 首页 → home route, 菜单 → scroll to menu section, 预约 → open order modal, 客服 → open contact method selector (WeChat/WhatsApp/Xiaohongshu), 我的 → user center (requires login).

#### Scenario: Tapping 预约 tab
- **WHEN** user taps the 预约 tab
- **THEN** the order modal SHALL open

#### Scenario: Tapping 客服 tab
- **WHEN** user taps the 客服 tab
- **THEN** a contact method selector SHALL appear showing WeChat, WhatsApp, and Xiaohongshu options

#### Scenario: Tapping 我的 tab when not logged in
- **WHEN** user taps the 我的 tab while not authenticated
- **THEN** the login modal SHALL open

### Requirement: 预约 tab visually prominent
The 预约 (subscribe/order) tab SHALL be visually distinct from other tabs — slightly larger icon or elevated/highlighted style to draw attention.

#### Scenario: 预约 tab styling
- **WHEN** the tab bar renders
- **THEN** the 预约 tab SHALL have a visually prominent style (larger, elevated, or different background)

### Requirement: Tab bar on admin pages
The mobile tab bar SHALL NOT appear on admin pages (routes starting with `/admin`).

#### Scenario: Admin pages without tab bar
- **WHEN** user navigates to any `/admin/*` route on mobile
- **THEN** the bottom tab bar SHALL NOT be displayed

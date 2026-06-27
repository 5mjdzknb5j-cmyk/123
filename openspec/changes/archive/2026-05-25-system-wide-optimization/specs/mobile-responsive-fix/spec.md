## ADDED Requirements

### Requirement: Mobile navigation usability
CapsuleNav mobile menu SHALL be fully functional: all nav items, contact actions, order lookup, and CTA button accessible on screens ≤ 640px.

#### Scenario: Mobile menu items
- **WHEN** user opens hamburger menu on mobile
- **THEN** all sections (套餐, 菜单, 关于我们, 配送范围, 常见问题, 联系我们, 查询订单) are listed and tappable

### Requirement: Menu tabs mobile scroll
MenuTabs on mobile SHALL horizontally scroll tabs if they overflow, with the active tab scrolled into view.

#### Scenario: Multiple week tabs on mobile
- **WHEN** menu has 3+ weeks of data on a 375px screen
- **THEN** tabs are horizontally scrollable, active tab is visible

### Requirement: Plan cards mobile layout
PlanCard grid SHALL stack to single column on screens ≤ 640px with full-width cards.

#### Scenario: Plans on mobile
- **WHEN** user views plans section on mobile
- **THEN** cards display in single column, full width, with readable text

### Requirement: Reveal animations mobile
Reveal animations SHALL trigger correctly on mobile, using IntersectionObserver with a lower threshold suitable for mobile scroll behavior.

#### Scenario: Scrolling on mobile triggers reveal
- **WHEN** user scrolls through sections on mobile
- **THEN** sections animate in as they enter viewport

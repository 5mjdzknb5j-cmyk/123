## ADDED Requirements

### Requirement: User center named "我的饭师傅"
The user center section SHALL be named "我的饭师傅". This name SHALL appear in navigation and page headers.

#### Scenario: User center header
- **WHEN** user navigates to the user center
- **THEN** the page header SHALL display "我的饭师傅"

### Requirement: User center sections
The user center SHALL contain the following sections accessible via tabs or links: 当前订单, 我的月卡, 我的权益, 我的地址, 联系客服.

#### Scenario: User center navigation
- **WHEN** user is on the user center page
- **THEN** navigation items for 当前订单, 我的月卡, 我的权益, 我的地址, 联系客服 SHALL be available

### Requirement: Monthly card view
The "我的月卡" section SHALL display the user's active monthly card orders with: total weeks (4), used weeks count, remaining weeks count, paused weeks, and per-week status (delivered/upcoming/paused).

#### Scenario: Monthly card status display
- **WHEN** user has an active monthly plan order
- **THEN** the monthly card view SHALL show a visual card with remaining weeks, week-by-week status, and options to pause/resume upcoming weeks

#### Scenario: No active monthly card
- **WHEN** user has no monthly plan orders
- **THEN** the view SHALL display "暂无月卡" with a link to subscribe

### Requirement: Benefits view
The "我的权益" section SHALL display: available redeem codes, referral rewards balance, compensation credits, and discount vouchers.

#### Scenario: Benefits overview
- **WHEN** user navigates to 我的权益
- **THEN** the page SHALL show categorized lists of: 兑换码 (unused codes), 推荐奖励 (referral reward status), 补偿抵扣 (compensation credits), 抵扣券 (discount vouchers)

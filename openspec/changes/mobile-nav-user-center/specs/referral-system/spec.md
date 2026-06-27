## ADDED Requirements

### Requirement: Unique referral code per user
Each registered user SHALL have a unique referral code automatically generated upon registration. The code SHALL be 6 alphanumeric characters, case-insensitive.

#### Scenario: Referral code generation
- **WHEN** a new user registers
- **THEN** a unique referral code SHALL be generated and stored in the `referral_codes` table

#### Scenario: User views their referral code
- **WHEN** user navigates to 我的权益 → 推荐奖励
- **THEN** their referral code SHALL be displayed with a copy button and sharing instructions

### Requirement: Referral code input on order form
The order form SHALL include an optional "推荐码" input field, SEPARATE from the "兑换码" input field. The referral code is for source tracking only and does not affect payment.

#### Scenario: User enters referral code during order
- **WHEN** user enters a valid referral code in the 推荐码 field
- **THEN** the system SHALL record the referral relationship (referrer → referee order)
- **AND** the referral code SHALL NOT affect the order amount

#### Scenario: Invalid referral code
- **WHEN** user enters a non-existent referral code
- **THEN** the system SHALL display a warning but allow order to proceed (referral is optional)

### Requirement: Referral tracking records
The system SHALL record each successful referral in a `referral_records` table with: referrer user ID, referee order number, referee name, status (pending/rewarded), reward amount, timestamp.

#### Scenario: Referral record created
- **WHEN** an order with a valid referral code is successfully submitted
- **THEN** a referral record SHALL be created with status "pending"

### Requirement: Admin referral management
The admin panel SHALL display referral statistics: total referrals, pending rewards, completed rewards. Admins SHALL be able to mark referrals as rewarded.

#### Scenario: Admin views referral stats
- **WHEN** admin navigates to the referral management section
- **THEN** referral statistics and a list of referral records SHALL be displayed

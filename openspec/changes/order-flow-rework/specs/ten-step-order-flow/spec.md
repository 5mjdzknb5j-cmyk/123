## ADDED Requirements

### Requirement: Order flow consists of 10 steps
The order modal SHALL guide users through 10 sequential steps. The step bar SHALL display 4 grouped stages (套餐 → 信息 → 配送 → 支付) while internally tracking 10 sub-steps.

#### Scenario: Step bar shows 4 groups
- **WHEN** the order modal opens
- **THEN** the step bar SHALL display 4 labeled stages: 套餐, 信息, 配送, 支付
- **AND** the active group SHALL be highlighted

### Requirement: Step 1 - Choose plan
The user SHALL select a meal plan (周卡 $140 or 月卡 $530).

#### Scenario: Plan selection
- **WHEN** user is on Step 1
- **THEN** plan options SHALL be displayed as selectable cards
- **AND** user MUST select a plan before proceeding

### Requirement: Step 2 - Choose delivery week(s)
The user SHALL select delivery week(s). Weekly plan selects 1 week. Monthly plan has 4-week quota and user selects which weeks to deliver.

#### Scenario: Weekly plan selects one week
- **WHEN** user selected weekly plan and is on Step 2
- **THEN** user SHALL select exactly 1 delivery week from available cycles

#### Scenario: Monthly plan selects weeks
- **WHEN** user selected monthly plan and is on Step 2
- **THEN** user SHALL be able to select up to 4 delivery weeks
- **AND** user MAY pause individual weeks later

### Requirement: Step 3 - Contact information
The user SHALL provide: name (required), phone (required), email (required), WeChat ID (required).

#### Scenario: All contact fields required
- **WHEN** user is on Step 3
- **THEN** name, phone, email, and WeChat fields SHALL all be marked as required
- **AND** user SHALL NOT proceed to Step 4 without filling all fields

### Requirement: Step 4 - Address search and selection
The user SHALL search and select an address via Google Places Autocomplete (see address-search spec).

#### Scenario: Address step
- **WHEN** user is on Step 4
- **THEN** a Google Places search input SHALL be displayed
- **AND** user MUST select an address from suggestions before proceeding

### Requirement: Step 5 - Supplementary unit info
The user MAY add Unit / Apartment / Level / door number information.

#### Scenario: Optional unit info
- **WHEN** user is on Step 5
- **THEN** an optional text field for unit/apartment info SHALL be displayed
- **AND** user MAY skip this step

### Requirement: Step 6 - Delivery notes (mandatory)
The user SHALL provide delivery notes / placement instructions. This field is REQUIRED.

#### Scenario: Delivery note required
- **WHEN** user is on Step 6
- **THEN** a textarea SHALL be displayed with placeholder "请写清楚放在哪里，例如门口左边鞋柜上、公寓大厅前台、车库门右侧、门铃 302、到门口请电话联系"
- **AND** the field SHALL be marked as required
- **AND** if empty, an error "请填写配送备注，方便配送员准确送达" SHALL be displayed

### Requirement: Step 7 - Placement photo upload
The user SHALL be offered an option to upload a placement location photo. This is optional but SHALL be strongly encouraged via prompt text.

#### Scenario: Photo upload prompt
- **WHEN** user is on Step 7
- **THEN** an upload area SHALL be displayed with text "上传门口、前台、公寓入口、鞋柜或车库照片，帮助配送员准确放餐"
- **AND** supported formats SHALL include JPG, PNG, HEIC
- **AND** max file size SHALL be 5MB with auto-compression

### Requirement: Step 8 - Drink/beverage choice
The user SHALL select a drink option (see drink-choice spec).

#### Scenario: Drink selection step
- **WHEN** user is on Step 8
- **THEN** drink options SHALL be displayed as radio buttons
- **AND** a default option SHALL be pre-selected

### Requirement: Step 9 - Payment
The user SHALL choose payment method: Stripe online, redeem code, or manual confirmation.

#### Scenario: Payment step
- **WHEN** user is on Step 9
- **THEN** payment method options SHALL be displayed
- **AND** order summary SHALL show plan, weeks, contact, address, delivery note, drink choice, and total amount

### Requirement: Step 10 - Order success page
After successful order, the user SHALL see: order number, plan/week summary, address, delivery notes, placement photo status, reheating instructions, and WeChat customer service contact.

#### Scenario: Success page content
- **WHEN** order is successfully submitted
- **THEN** the success page SHALL display order number, plan details, delivery address, and a reheating guide
- **AND** WeChat customer service (fanshifu2026) SHALL be displayed for follow-up

### Requirement: Step navigation
Users SHALL be able to navigate back to previous steps. Forward navigation SHALL only be allowed when current step validation passes.

#### Scenario: Back navigation
- **WHEN** user clicks a completed step in the step bar
- **THEN** the form SHALL navigate back to that step with previously entered data preserved

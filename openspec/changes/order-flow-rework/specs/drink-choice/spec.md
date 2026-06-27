## ADDED Requirements

### Requirement: Drink choice on orders
Each order SHALL include a drink/beverage choice field. Options are: "水/饮品" (water/beverage, default), "换汤" (swap for soup), "无所谓" (no preference).

#### Scenario: Default drink selection
- **WHEN** user reaches the drink choice step
- **THEN** "水/饮品" SHALL be pre-selected as the default option

#### Scenario: User selects soup
- **WHEN** user selects "换汤"
- **THEN** the order SHALL store drink_choice as "soup"

#### Scenario: Drink choice stored in order
- **WHEN** an order is submitted with drink_choice "soup"
- **THEN** the Order record SHALL have drink_choice = "soup"
- **AND** the admin order detail SHALL display the drink choice

### Requirement: Drink choice field in Order model
The Order model SHALL include a `drink_choice` field with allowed values: "water" (default), "soup", "any". The field SHALL default to "water" if not provided.

#### Scenario: Order model field
- **WHEN** an order is created without specifying drink_choice
- **THEN** drink_choice SHALL default to "water"

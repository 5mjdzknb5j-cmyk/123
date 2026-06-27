## ADDED Requirements

### Requirement: Dish library data model
The system SHALL maintain a `dishes` table with fields: id, name, category, spice_level (0-3), flavor_tags (JSON array), description, status (active/archived), created_at. Categories SHALL be: "main" (招牌硬菜/主菜), "secondary" (家常肉菜/次主菜), "vegetable" (家常素菜/配菜), "egg" (蛋菜/清爽配菜), "tofu" (豆腐/豆制品).

#### Scenario: Dish created with category
- **WHEN** admin creates a dish "土豆炖牛肉" with category "main" and spice_level 1
- **THEN** the dish SHALL be stored in the dishes table with the specified fields

### Requirement: Admin dish library page
The admin panel SHALL include a "菜品库" page where dishes can be listed (with category filter), created, edited, and archived. The page SHALL group dishes by category.

#### Scenario: Admin views dish library
- **WHEN** admin navigates to the dish library page
- **THEN** dishes SHALL be displayed grouped by category tabs (主菜/次主菜/素菜/蛋菜/豆腐)
- **AND** each dish SHALL show name, spice_level indicator, and flavor tags

#### Scenario: Admin adds a new dish
- **WHEN** admin fills in dish name, category, spice level, tags and submits
- **THEN** the dish SHALL be created and appear in the appropriate category list

### Requirement: Menu creation uses dish picker
When creating/editing a weekly menu in the admin, the dish1 and dish2 fields SHALL provide a searchable dropdown that lists dishes from the dish library, filtered by category. Manual text input SHALL still be allowed as fallback.

#### Scenario: Admin picks dish from library
- **WHEN** admin clicks the dish1 field on the menu editor
- **THEN** a searchable dropdown SHALL appear with dishes from the library
- **AND** selecting a dish SHALL populate the dish name and link the dish_id

### Requirement: Pairing rule hints
When composing a weekly menu, the admin interface SHALL display non-blocking warning hints if pairing rules are violated. Rules: (1) each day should be 1 main + 1 side dish, (2) avoid two heavy-flavored dishes on same day, (3) stew/braised main should pair with light vegetable, (4) spicy dishes <=2 days per week, (5) beef/lamb not on consecutive days, (6) fish <=1 per week.

#### Scenario: Pairing rule warning
- **WHEN** admin schedules beef on Monday and Tuesday
- **THEN** a non-blocking warning "牛羊肉不建议连续两天" SHALL be displayed
- **AND** admin SHALL still be able to save the menu

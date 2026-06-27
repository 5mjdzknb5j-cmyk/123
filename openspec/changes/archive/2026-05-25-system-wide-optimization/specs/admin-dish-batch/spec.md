## ADDED Requirements

### Requirement: Batch delete all dishes
Admin DishLibraryView SHALL provide a "删除全部" button that clears all dishes in the current category after confirmation.

#### Scenario: Admin deletes all main dishes
- **WHEN** admin clicks "删除全部" on the main dish category and confirms
- **THEN** system deletes all dishes in that category via batch API call

#### Scenario: Admin cancels batch delete
- **WHEN** admin clicks "删除全部" and clicks cancel on confirmation dialog
- **THEN** no dishes are deleted

### Requirement: Batch import dishes
Admin DishLibraryView SHALL support importing dishes from JSON or CSV. A new endpoint `POST /api/admin/dishes/import` SHALL accept an array of dish objects.

#### Scenario: Admin imports JSON
- **WHEN** admin pastes or uploads a JSON array `[{name, category, spice_level, flavor_tags}]`
- **THEN** system creates all dishes and shows success count

#### Scenario: Admin imports CSV
- **WHEN** admin uploads a CSV file with headers matching dish fields
- **THEN** system parses CSV, creates dishes, and reports success/error count

#### Scenario: Import with validation errors
- **WHEN** imported data contains rows with missing required field (name)
- **THEN** system skips invalid rows and reports which rows failed

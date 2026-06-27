## ADDED Requirements

### Requirement: Full plan editing
Admin PlansView SHALL support editing all plan fields: name, price, original_price, per_meal_price, description, weeks, days_per_week, dishes_per_day, rice_per_day, and is_active.

#### Scenario: Admin edits plan price
- **WHEN** admin clicks edit on a plan and changes the price
- **THEN** system calls `PATCH /api/admin/plans/:id` with updated fields and refreshes the view

#### Scenario: Admin edits plan description
- **WHEN** admin modifies plan name or description and saves
- **THEN** changes are persisted and immediately reflected in the plan card

### Requirement: Plan feature management inline
Admin SHALL be able to add, edit, and delete plan features directly within the plan edit dialog.

#### Scenario: Admin adds a feature
- **WHEN** admin clicks "添加特色" within a plan
- **THEN** system creates a new feature via `POST /api/admin/plan-features`

#### Scenario: Admin deletes a feature
- **WHEN** admin clicks delete on a feature
- **THEN** system removes the feature via `DELETE /api/admin/plan-features/:id`

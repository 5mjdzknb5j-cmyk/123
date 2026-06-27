## ADDED Requirements

### Requirement: Calendar-based cycle date selection
Admin CyclesView SHALL use date picker components (el-date-picker) for week_start, start_date, and end_date fields instead of text inputs.

#### Scenario: Admin creates a new cycle
- **WHEN** admin opens the new cycle form
- **THEN** date fields display calendar pickers that output `YYYY-MM-DD` format

#### Scenario: Admin selects invalid date range
- **WHEN** admin selects an end_date earlier than start_date
- **THEN** system shows validation error "结束日期不能早于开始日期"

### Requirement: Cycle plan type selector
Admin SHALL select plan type (weekly/monthly) from a dropdown instead of typing.

#### Scenario: Admin creates a weekly cycle
- **WHEN** admin selects "weekly" from plan type dropdown and fills dates
- **THEN** system creates a cycle with plan_code = "weekly"

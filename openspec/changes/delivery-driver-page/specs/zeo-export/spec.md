## ADDED Requirements

### Requirement: CSV export for Zeo route planning
The admin delivery management page SHALL provide a "导出 CSV" button that exports delivery data in a format compatible with Zeo route planning. The export SHALL use structured address fields (street_address, unit_number, suburb, postcode, state). Placement photos SHALL NOT be included in the export.

#### Scenario: Admin exports CSV
- **WHEN** admin clicks "导出 CSV" on the delivery page
- **THEN** a CSV file SHALL be downloaded containing columns: stop_order, customer_name, phone, street_address, unit_number, suburb, postcode, state, delivery_note
- **AND** rows SHALL be filtered to the selected date and route group

#### Scenario: Export with structured address
- **WHEN** an order has street_address "123 Main St", unit_number "Unit 5", suburb "Parramatta", postcode "2150", state "NSW"
- **THEN** the CSV SHALL contain these as separate columns for Zeo compatibility

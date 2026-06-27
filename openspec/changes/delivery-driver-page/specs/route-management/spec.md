## ADDED Requirements

### Requirement: Route group assignment
The admin SHALL be able to assign orders to route groups (e.g., "A", "B", "C"). The route group SHALL be stored on the Order model as `route_group` field.

#### Scenario: Admin assigns route group
- **WHEN** admin selects orders and assigns them to route "A"
- **THEN** the selected orders SHALL have `route_group` set to "A"

### Requirement: Stop order within route
Each order within a route group SHALL have a `stop_order` integer field indicating the delivery sequence. Admin SHALL be able to reorder stops.

#### Scenario: Admin sets stop order
- **WHEN** admin sets stop_order for orders in route "A"
- **THEN** orders SHALL be displayed in stop_order sequence on the driver page

### Requirement: Driver management
The admin SHALL be able to create, edit, and deactivate driver accounts. Each driver has: name, phone, password, status (active/inactive).

#### Scenario: Admin creates driver
- **WHEN** admin fills in driver name, phone, and password and submits
- **THEN** a new driver account SHALL be created
- **AND** the driver SHALL be able to log in

### Requirement: Route-to-driver assignment
The admin SHALL be able to assign a route group to a driver for a specific date. A driver sees only tasks from their assigned route.

#### Scenario: Admin assigns route A to driver
- **WHEN** admin assigns route "A" for today to driver "张三"
- **THEN** driver "张三" SHALL see only route "A" orders when logging into driver page

### Requirement: Admin delivery management UI
The admin delivery page SHALL show orders grouped by route with drag-to-reorder capability for stop order, and dropdown/button for route group assignment and driver assignment.

#### Scenario: Admin views delivery management
- **WHEN** admin opens the delivery management page
- **THEN** orders SHALL be displayed grouped by route (A, B, C, unassigned)
- **AND** each group SHALL show assigned driver name and stop count

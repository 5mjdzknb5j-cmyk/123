## ADDED Requirements

### Requirement: Driver login
Delivery drivers SHALL authenticate via phone number + password using a dedicated login endpoint. The driver session SHALL use a separate JWT token from admin and user tokens.

#### Scenario: Driver logs in
- **WHEN** driver enters valid phone and password at `/driver/login`
- **THEN** a driver JWT token SHALL be issued and stored in localStorage
- **AND** driver SHALL be redirected to their task list

### Requirement: Driver task list
The driver page SHALL display today's delivery tasks as a card list, ordered by stop_order within the driver's assigned route. Each card SHALL show: stop number, customer name, phone (tappable to call), full address, delivery notes, placement photo thumbnail, today's dishes, and a status action button.

#### Scenario: Driver views today's tasks
- **WHEN** driver opens the driver page
- **THEN** a list of delivery task cards SHALL be displayed for today's date
- **AND** cards SHALL be ordered by stop_order

#### Scenario: Empty task list
- **WHEN** driver has no assigned deliveries for today
- **THEN** a message "今日无配送任务" SHALL be displayed

### Requirement: Task card phone link
The customer phone number on each task card SHALL be a tappable `tel:` link allowing drivers to call directly from mobile.

#### Scenario: Driver taps phone number
- **WHEN** driver taps the phone number on a task card
- **THEN** the device's phone dialer SHALL open with the customer's number

### Requirement: Placement photo full-screen view
The placement photo thumbnail on each task card SHALL be clickable. Clicking SHALL open a full-screen lightbox overlay showing the photo at full resolution.

#### Scenario: Driver views placement photo
- **WHEN** driver taps the placement photo thumbnail
- **THEN** a full-screen overlay SHALL display the photo
- **AND** driver can close the overlay by tapping outside or a close button

### Requirement: Delivery status update
Each task card SHALL have a status action button. The driver SHALL be able to mark a delivery as "已送达" (delivered). The status update SHALL persist to the backend.

#### Scenario: Driver marks delivery as completed
- **WHEN** driver taps "已送达" on a task card
- **THEN** the card SHALL update to show delivered status
- **AND** a PATCH request SHALL update the order's delivery status on the backend

### Requirement: Driver page mobile-first
The driver page SHALL be designed mobile-first with large tap targets, clear typography, and minimal scrolling per card. It SHALL work well on common mobile browsers (Chrome, Safari).

#### Scenario: Driver page on mobile
- **WHEN** driver opens the page on a mobile phone
- **THEN** cards SHALL be full-width, buttons SHALL have minimum 44px tap targets, and text SHALL be easily readable

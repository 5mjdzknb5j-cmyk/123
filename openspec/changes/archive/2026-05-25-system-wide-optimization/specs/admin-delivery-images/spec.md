## ADDED Requirements

### Requirement: Delivery list shows placement images
Admin DeliveryView SHALL display the order's placement_image as a clickable thumbnail in the delivery table.

#### Scenario: Order has placement image
- **WHEN** admin views delivery list and an order has a placement_image URL
- **THEN** a thumbnail (60x60) is shown in the table; clicking opens full-size in a lightbox

#### Scenario: Order has no placement image
- **WHEN** order has no placement_image
- **THEN** the image column shows a "无图" placeholder

### Requirement: Delivery list export includes images
Delivery export SHALL include placement image URLs in the exported data. For PDF/print export, images SHALL be embedded.

#### Scenario: Admin exports delivery list as CSV
- **WHEN** admin clicks export
- **THEN** exported CSV includes a "placement_image" column with full URLs

#### Scenario: Admin prints delivery list
- **WHEN** admin clicks print/PDF export
- **THEN** each order row includes the placement image rendered inline

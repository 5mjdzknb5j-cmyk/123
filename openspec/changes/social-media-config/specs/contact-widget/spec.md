## ADDED Requirements

### Requirement: Reusable contact widget component
The frontend SHALL have a `ContactWidget.vue` component that displays social media contact information. The component SHALL support multiple display modes via a `mode` prop.

#### Scenario: Hint mode on hero section
- **WHEN** ContactWidget renders with `mode="hint"` on the hero section
- **THEN** it SHALL display a single-line text like "有问题？微信咨询：fanshifu2026"
- **AND** it SHALL use subtle, non-intrusive styling

#### Scenario: Card mode on footer
- **WHEN** ContactWidget renders with `mode="card"` on the footer or success page
- **THEN** it SHALL display WeChat, WhatsApp, and Xiaohongshu as cards with QR code images (if uploaded), account names, and usage descriptions
- **AND** cards SHALL use white background, light gray borders, large border-radius

#### Scenario: Alert mode on delivery area
- **WHEN** ContactWidget renders with `mode="alert"` after a suburb is not found
- **THEN** it SHALL display a message guiding the user to contact WeChat customer service for coverage requests

### Requirement: Contact widget displays at 6 locations
The contact/social media information SHALL be displayed at: (1) hero section below CTAs, (2) delivery area query for uncovered suburbs, (3) order modal near payment/notes section, (4) order success page, (5) site footer as full contact module, (6) FAQ section below answers.

#### Scenario: Footer shows full social media module
- **WHEN** the site footer renders
- **THEN** a "联系与关注" section SHALL display WeChat, WhatsApp, and Xiaohongshu with QR codes
- **AND** the section SHALL maintain black/white/gray theme styling

#### Scenario: Order success page shows customer service
- **WHEN** the order success page renders
- **THEN** WeChat and WhatsApp contact information SHALL be displayed for order follow-up

### Requirement: Contact widget visual style
The contact widget SHALL follow the black/white/gray theme. Platform icons MAY retain their original colors. QR code cards SHALL use white background, light gray borders, large border-radius, and light shadow. No large green or red backgrounds.

#### Scenario: QR code card styling
- **WHEN** a QR code card renders
- **THEN** it SHALL have white background, border-radius >= 12px, and subtle shadow
- **AND** no large colored backgrounds SHALL be used

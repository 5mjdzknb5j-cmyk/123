## ADDED Requirements

### Requirement: Menu displays as text-only cards
The weekly menu module SHALL display each day's menu as a text-only card. Each card SHALL include: day of week, date, dish 1 name, dish 2 name, rice ×2, drink/soup option, spice level indicator, and flavor tags. No dish photographs SHALL be displayed.

#### Scenario: Daily menu card content
- **WHEN** the menu section renders a day's card
- **THEN** the card SHALL show the weekday label (e.g., "周一"), date, two dish names in dark text, "米饭 ×2", drink/soup text, and optional spice/flavor tags in light gray
- **AND** no `<img>` elements SHALL appear within the menu card

### Requirement: Menu card visual style
Menu cards SHALL use white background, light gray borders, large border-radius, dark text for dish names, and muted gray for secondary information (tags, drink). The overall layout SHALL be clean and minimal.

#### Scenario: Menu card styling
- **WHEN** a daily menu card renders
- **THEN** it SHALL have `background: #fff`, `border: 1px solid var(--gray-200)`, `border-radius` >= 12px
- **AND** dish names SHALL be in dark color (`--gray-900` or `--primary`)
- **AND** tags and secondary info SHALL use `--gray-400` or lighter

### Requirement: Menu section header
The menu section SHALL have title "下周菜单预告" and subtitle "每周提前公布下周菜单，预约下周配送。"

#### Scenario: Menu section header text
- **WHEN** the menu section renders
- **THEN** the section title SHALL be "下周菜单预告"
- **AND** the subtitle SHALL be "每周提前公布下周菜单，预约下周配送。"

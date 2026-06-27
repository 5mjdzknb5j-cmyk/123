## ADDED Requirements

### Requirement: Default to next week menu
MenuTabs SHALL default to showing next week's menu on initial load. If next week has no menu data, fallback to the nearest future week, then current week.

#### Scenario: Next week menu exists
- **WHEN** page loads and next week has menu data
- **THEN** next week tab is active by default

#### Scenario: Next week menu does not exist
- **WHEN** page loads and next week has no menu data but current week does
- **THEN** current week tab is active as fallback

### Requirement: Clear week label display
Each tab SHALL display a human-readable label: "本周菜单" for current week, "下周菜单" for next week, with date range appended.

#### Scenario: Tab labels display correctly
- **WHEN** menu tabs render with both weeks available
- **THEN** tabs show "本周菜单 · M/D-M/D" and "下周菜单 · M/D-M/D"

### Requirement: Show empty state when no menu
MenuTabs SHALL show a friendly empty state when no menu data exists for any week.

#### Scenario: No menus available
- **WHEN** backend returns empty menu data
- **THEN** section displays "菜单正在准备中，敬请期待" message

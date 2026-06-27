## ADDED Requirements

### Requirement: Content groups match frontend components
Admin ContentView SHALL define groups and keys that exactly match what frontend components consume: hero, about, values/why_us, menu section titles, FAQ entries, contact, footer.

#### Scenario: Admin edits hero title
- **WHEN** admin changes hero_title value in ContentView
- **THEN** frontend HeroSection displays the updated title

#### Scenario: Admin edits FAQ content
- **WHEN** admin adds/edits FAQ entries under a "faq" group
- **THEN** frontend FaqSection renders the updated questions and answers

### Requirement: Content key auto-discovery
ContentView SHALL show all content keys that exist in the database, even if not in the hardcoded `KEY_LABELS` map, with a fallback display of the raw key name.

#### Scenario: Unknown key exists in database
- **WHEN** a content key exists in DB but not in KEY_LABELS
- **THEN** ContentView displays it with its raw key as label, editable by admin

### Requirement: Add missing content groups
ContentView SHALL include groups for: `faq` (FAQ 问答), `menu` (菜单区域标题), `values` (我们的优势).

#### Scenario: Admin sees all groups
- **WHEN** admin opens ContentView
- **THEN** all groups (hero, about, values, menu, faq, contact, footer) are visible as tabs

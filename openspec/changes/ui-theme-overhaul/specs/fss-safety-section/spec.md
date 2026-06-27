## ADDED Requirements

### Requirement: FSS food safety section exists
The home page SHALL include a dedicated Food Safety section, separate from the USP grid. It SHALL appear after the delivery area section and before the FAQ/footer area.

#### Scenario: FSS section visible on home page
- **WHEN** the home page loads and user scrolls
- **THEN** a distinct "Food Safety" section SHALL be visible
- **AND** it SHALL NOT be merged into the USP grid cards

### Requirement: FSS section content
The FSS section SHALL display: (1) title "看得见的安心", (2) subtitle "已取得 Food Safety Supervisor（FSS）证书，按食品安全要求建立备餐、降温、打包与配送流程。", (3) body text explaining pre-order cooking, physical cooling, cold storage, ice bag + insulated bag delivery, and reheating advice.

#### Scenario: FSS section displays required copy
- **WHEN** the FSS section renders
- **THEN** the title SHALL be "看得见的安心"
- **AND** the body SHALL mention "预约制备餐", "物理降温", "冰袋与保温袋配送"
- **AND** the body SHALL NOT contain terms "冷链配送", "绝对安全", or "不滋生细菌"

### Requirement: FSS section visual style
The FSS section SHALL follow the black/white/gray theme. It MAY use a subtle light gray background for contrast. Icons (if used) SHALL be line-style in neutral tones.

#### Scenario: FSS section styling
- **WHEN** the FSS section renders
- **THEN** it SHALL use neutral colors consistent with the BW theme
- **AND** no food photographs SHALL appear in this section

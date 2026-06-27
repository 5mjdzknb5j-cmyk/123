## ADDED Requirements

### Requirement: Black-white-gray color system
The global CSS variables SHALL define a black/white/gray palette as the primary color system. The primary action color SHALL be charcoal black (#1a1a1a). No blue (#2563eb) or warm orange (#f97316) SHALL remain as brand colors. Low-saturation functional colors (muted teal, gray-green, slate) MAY be used sparingly for module differentiation only.

#### Scenario: CSS variables define new palette
- **WHEN** the application loads
- **THEN** `:root` variables SHALL include `--primary: #1a1a1a`, `--primary-hover: #333333`, `--accent: #2d5a3d`, and the gray scale SHALL use cool-white tones

#### Scenario: No blue or warm orange in public pages
- **WHEN** any public-facing page renders (home, order, lookup, profile)
- **THEN** no element SHALL use `--blue`, `--warm`, or their hex equivalents as background, border, or text color

### Requirement: Primary button style
All primary action buttons on public pages SHALL use a solid dark background (charcoal black or deep dark-green), white text, pill border-radius. On hover, the background SHALL lighten slightly.

#### Scenario: Primary button rendering
- **WHEN** a primary CTA button renders (e.g., "预约下周", "立即订阅")
- **THEN** the button SHALL have `background: var(--primary)`, `color: #fff`, `border-radius: var(--radius-pill)`

### Requirement: Secondary button style
All secondary buttons on public pages SHALL use a white/transparent background with a dark border (charcoal or dark gray), dark text. No blue borders.

#### Scenario: Secondary button rendering
- **WHEN** a secondary button renders (e.g., "查看菜单")
- **THEN** the button SHALL have `background: transparent` or `#fff`, `border: 1px solid var(--gray-800)`, dark text color

### Requirement: Brand slogan update
The brand slogan SHALL be "好好吃饭，营养省心。" across all occurrences. The positioning sentence SHALL be "悉尼本地预约制家常餐订阅服务。"

#### Scenario: Hero section displays new slogan
- **WHEN** the home page hero section renders
- **THEN** the main headline SHALL display "好好吃饭，营养省心"

#### Scenario: Footer or brand section displays positioning
- **WHEN** the brand section or footer renders
- **THEN** the copy SHALL reference "预约制家常餐订阅服务" rather than "外卖" or "点餐"

### Requirement: Glass and decorative effects use neutral tones
All glass/blur effects and decorative elements SHALL use neutral gray or cool-white tones. No blue-tinted or orange-tinted decorative circles.

#### Scenario: Hero decorative elements
- **WHEN** the hero section renders
- **THEN** any decorative blur circles SHALL use neutral gray tones (e.g., `rgba(0,0,0,0.05)`) instead of blue or orange tints

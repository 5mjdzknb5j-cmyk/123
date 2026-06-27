## ADDED Requirements

### Requirement: Menu share image generation
The system SHALL provide a "生成分享图" button that creates a downloadable PNG image of the weekly menu. The image SHALL contain: title "饭师傅 · 小饭桌 下周菜单", Monday-to-Friday daily menus (date + dish1 + dish2), brand slogan "好好吃饭，营养省心", social media info (微信 fanshifu2026, 小红书 fanshifu2026), and QR code(s) if configured.

#### Scenario: Generate share image
- **WHEN** user or admin clicks "生成分享图" on the menu section
- **THEN** a PNG image SHALL be generated containing the weekly menu in text format
- **AND** the image SHALL include brand info and social media contacts at the bottom

#### Scenario: Download share image
- **WHEN** the share image is generated
- **THEN** user SHALL be able to download the image as PNG
- **AND** user SHALL be able to long-press (mobile) to save

### Requirement: Share image visual style
The share image SHALL follow the black/white/gray theme. Menu items SHALL be displayed as text (no dish photos). The layout SHALL be clean with adequate white space. QR codes MAY use their original appearance. No large colored backgrounds.

#### Scenario: Share image styling
- **WHEN** the share image renders
- **THEN** the background SHALL be white or very light gray
- **AND** text SHALL be in dark colors
- **AND** no food photographs SHALL appear in the image

### Requirement: Share image accessible from public menu section
The "生成分享图" button SHALL be available on the public-facing menu section of the homepage, allowing any visitor to generate and share the weekly menu.

#### Scenario: Public menu share button
- **WHEN** user views the menu section on the homepage
- **THEN** a "生成分享图" or "分享菜单" button SHALL be visible
- **AND** clicking it SHALL trigger image generation without requiring login

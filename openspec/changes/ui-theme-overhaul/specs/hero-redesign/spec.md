## ADDED Requirements

### Requirement: Abstract Weekly Plan card replaces food photo
The hero section SHALL NOT display any real food photograph. Instead, it SHALL display an abstract "Weekly Meal Plan" card showing Mon through Fri, each day labeled with "两菜 · 两饭". The card SHALL use white background, light gray borders, fine lines, and minimal calendar-style icons.

#### Scenario: Hero renders without food image
- **WHEN** the home page loads
- **THEN** the hero section SHALL NOT contain any `<img>` referencing food photos (e.g., `hero-bento.jpg`)
- **AND** the hero SHALL display a stylized Weekly Plan card with 5 day labels

#### Scenario: Weekly Plan card content
- **WHEN** the Weekly Plan card renders
- **THEN** it SHALL show Mon / Tue / Wed / Thu / Fri labels
- **AND** each day SHALL display "两菜 · 两饭" text
- **AND** the card SHALL use white background with light gray borders and subtle shadow

### Requirement: Hero copy structure
The hero section SHALL display in order: (1) top tag "Sydney West · 预约制家常餐", (2) main headline "好好吃饭，营养省心。", (3) subtitle explaining the weekly meal service with delivery before 18:00, (4) helper text "不用买菜，不用做饭，不用每天纠结吃什么。", (5) primary CTA "预约下周", (6) secondary CTA "查看菜单", (7) light hint "不确定是否配送？微信咨询：fanshifu2026".

#### Scenario: Hero copy renders in correct order
- **WHEN** the hero section renders
- **THEN** the eyebrow tag SHALL read "Sydney West · 预约制家常餐"
- **AND** the main headline SHALL read "好好吃饭，营养省心。"
- **AND** the subtitle SHALL mention "周一至周五，每天下午 18:00 前送达两菜两饭"
- **AND** a WeChat hint SHALL appear below the CTAs

### Requirement: Hero visual style
The hero SHALL use a clean white or very light gray background. No large colored gradients. Decorative floating elements (if any) SHALL be subtle neutral-toned glass cards, not food-related imagery.

#### Scenario: Hero background
- **WHEN** the hero section renders
- **THEN** the background SHALL be white or light gray (`--gray-50` or lighter)
- **AND** no gradient SHALL use blue, orange, or saturated colors

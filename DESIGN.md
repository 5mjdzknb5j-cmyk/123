# 饭师傅小饭桌 DESIGN.md

## Design Direction

饭师傅的前台以手机端下单为主。整体应接近 iOS / Apple 风格：清爽、安静、精确，界面元素退到内容后面，让用户快速知道套餐、菜单、配送范围和支付状态。

不要做厚重餐饮风、复古网页风、满屏渐变、过度插画或复杂 GSAP 场景。动效只服务于触感和方向感。

## Visual Principles

- Canvas: mostly pure white and Apple-like off-white.
- Text: near-black, not pure black.
- Accent: one primary blue for actions and links.
- Food warmth: only use very少量 warm accent for food/payment states, never dominate.
- Elevation: soft and low; prefer hairline borders over heavy shadows.
- Corners: iOS-like rounded surfaces, usually 18-24px on mobile cards and sheets.
- Typography: SF Pro/system stack, tight but readable Chinese spacing, no negative tracking.
- Mobile: touch targets at least 44px, avoid horizontal overflow, avoid viewport-width font scaling.

## Tokens

```css
--brand: #0066cc;
--brand-dark: #004f9f;
--brand-light: #2997ff;
--brand-tint: #eef6ff;
--ink: #1d1d1f;
--paper: #ffffff;
--wash: #f5f5f7;
--line: #e0e0e0;
--text-secondary: #6e6e73;
--text-muted: #86868b;
--r-card-mobile: 22px;
--r-sheet-mobile: 24px;
--motion-fast: 170ms;
--motion: 280ms;
--motion-slow: 420ms;
--ease-out: cubic-bezier(0.22, 1, 0.36, 1);
```

## Components

### Navigation

Use frosted white chrome with a thin border. On mobile, the menu opens as a light sheet below the nav. Links should fade/slide in lightly with GSAP, not snap or bounce.

### Cards

Cards should feel like iOS grouped surfaces:

- background `rgba(255,255,255,0.9)`
- 1px hairline border
- subtle shadow only when needed
- no nested decorative cards
- clear hierarchy: title, one short description, primary action

### Modals / Sheets

Mobile order and login modals are bottom sheets. Animation should be:

- overlay fade: 140-180ms
- sheet y: 14-18px to 0
- content stagger: max 12-18 items
- no blur/flying elements

### Toasts

Use modern floating pill/bottom toast. Never use native alert-style windows.

### Menus

Menu switching should feel immediate. Animate only visible day cards with small y movement and opacity. No large scroll hijack.

## Motion Rules

Use GSAP only for:

- modal open/step changes
- mobile menu open/close
- menu day card replacement
- delivery postcode result
- small feedback panels

Do not use GSAP for:

- full-page route transitions on mobile
- large table row animations on mobile
- decorative loops that run forever
- expensive filters/blur during scroll

Preferred mobile values:

```ts
y: 6-18
scale: 0.992-0.998
duration: 0.18-0.30
stagger: 0.01-0.018
ease: "power2.out"
```

Always respect `prefers-reduced-motion`.

## Content Tone

Use simple customer-facing language:

- "18:00 前送到家"
- "下周菜单提前看"
- "工作日每天送"
- "需要改地址或暂停，请微信联系"

Avoid technical backend terms on the customer side.

## Do Not

- Do not replace the logo.
- Do not use heavy orange, muddy green, or random multi-color accents.
- Do not add stock food photos unless quality is controlled.
- Do not make the site look like a dashboard.
- Do not let animation make checkout slower.
- Do not create visual noise just to show GSAP.

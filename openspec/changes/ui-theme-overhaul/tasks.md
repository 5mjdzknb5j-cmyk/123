## 1. Color System & Global Styles

- [x] 1.1 Rewrite `variables.css`: replace `--blue`/`--warm` with `--primary: #1a1a1a`, `--primary-hover: #333`, `--accent: #2d5a3d`; adjust gray scale to cool-white tones; remove blue gradient tokens
- [x] 1.2 Update `base.css`: adjust body/link/selection colors to use new neutral palette
- [x] 1.3 Search and replace all hardcoded blue/orange hex values (`#2563eb`, `#f97316`, `#1d4ed8`, `#60a5fa`, `#fdba74`) across all `.vue` and `.css` files in `frontend/src/`

## 2. Navigation & Buttons

- [x] 2.1 Update `CapsuleNav.vue`: change "订阅" button from blue to `--primary` (charcoal), update hover/active states, remove any blue accents
- [x] 2.2 Define `.btn-primary` and `.btn-secondary` utility classes in `base.css` or `variables.css` using the new palette (dark solid primary, white-border secondary)

## 3. Hero Section Redesign

- [x] 3.1 Rewrite `HeroSection.vue`: remove `hero-bento.jpg` image and food-related floating tags
- [x] 3.2 Implement abstract Weekly Plan card (Mon-Fri, each showing "两菜 · 两饭") with white bg, gray borders, subtle shadow, minimal calendar icons
- [x] 3.3 Update hero copy: eyebrow "Sydney West · 预约制家常餐", headline "好好吃饭，营养省心。", subtitle with delivery description, helper text, WeChat hint
- [x] 3.4 Replace decorative blue/orange blur circles with neutral gray tones
- [x] 3.5 Update hero buttons: primary "预约下周" (dark solid), secondary "查看菜单" (white + dark border)

## 4. Brand & USP Sections

- [x] 4.1 Update `BrandSection.vue`: change headline to brand positioning "不是外卖…预约制家常餐订阅服务", update copy to match plan document
- [x] 4.2 Update `UspGrid.vue`: review and adjust card content/icons, ensure neutral color scheme
- [x] 4.3 Update `HowSteps.vue`: ensure step indicators and text use new palette

## 5. Menu Section

- [x] 5.1 Rework `MenuTabs.vue`: replace any dish images with text-only daily cards showing weekday, date, dish1, dish2, rice×2, drink, spice level, flavor tags
- [x] 5.2 Style menu cards: white bg, gray-200 border, large radius, dark dish names, muted gray tags
- [x] 5.3 Update menu section header to "下周菜单预告" / "每周提前公布下周菜单，预约下周配送。"

## 6. FSS Food Safety Section

- [x] 6.1 Create new `FssSafetySection.vue` component with title "看得见的安心", subtitle about FSS certificate, body about prep/cooling/delivery process
- [x] 6.2 Style FSS section: neutral background, line-style icons, no food photos
- [x] 6.3 Register `FssSafetySection` in `HomeView.vue` after DeliveryArea section

## 7. Plan Cards & Other Sections

- [x] 7.1 Update `PlanCard.vue`: weekly plan white card, monthly plan dark card; remove any blue accents
- [x] 7.2 Update `DeliveryArea.vue`: ensure input/button colors match new palette
- [x] 7.3 Update `RedeemSection.vue`: adjust button and card colors to new palette

## 8. Footer

- [x] 8.1 Update `SiteFooter.vue`: add social media contact section (WeChat fanshifu2026, WhatsApp, 小红书), maintain dark footer with new neutral accents
- [x] 8.2 Update footer brand tagline to "好好吃饭，营养省心"

## 9. Modal & Login Components

- [x] 9.1 Update `OrderModal.vue`: replace blue step indicators, buttons, and accents with new palette colors
- [x] 9.2 Update `LoginModal.vue`: adjust button and link colors to new palette

## 10. Verification

- [x] 10.1 Visual review: verify no blue or orange remnants on any public page
- [x] 10.2 Verify admin pages still function (Element Plus styles should be unaffected)
- [x] 10.3 Run `npm run build` to confirm no TypeScript or build errors

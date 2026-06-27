## 1. Backend: Social Media Content Keys

- [x] 1.1 Seed `site_content` table with default social media keys: `social_wechat_id` (fanshifu2026), `social_wechat_qr`, `social_whatsapp_name` (饭师傅), `social_whatsapp_qr`, `social_xhs_id` (fanshifu2026), `social_xhs_name` (饭师傅), `social_xhs_qr`, `social_service_hint`
- [x] 1.2 Create migration script `migrations/006_social_content_seeds.sql` to insert default social keys

## 2. Admin: Social Config Page

- [x] 2.1 Create `SocialConfigView.vue` in admin views with dedicated form fields for each social media account (text inputs for IDs/names, image uploaders for QR codes, textarea for service hint)
- [x] 2.2 Register the new admin route `/admin/social-config` in `router/index.ts` and add sidebar navigation item in `AdminLayout.vue`
- [x] 2.3 Implement save logic: update `site_content` keys via existing admin content PATCH endpoint

## 3. Frontend: ContactWidget Component

- [x] 3.1 Create `ContactWidget.vue` component with `mode` prop supporting "hint", "card", and "alert" display modes
- [x] 3.2 Mode "hint": single-line WeChat contact text with subtle styling
- [x] 3.3 Mode "card": full social media cards with QR images, account names, usage descriptions; white bg, gray border, large radius
- [x] 3.4 Mode "alert": guidance message for uncovered delivery areas to contact WeChat customer service
- [x] 3.5 Load social media data from `useContentStore` (already fetches all site_content)

## 4. Frontend: Plant ContactWidget in 6 Locations

- [x] 4.1 `HeroSection.vue`: add `ContactWidget mode="hint"` below CTA buttons
- [x] 4.2 `DeliveryArea.vue`: add `ContactWidget mode="alert"` when suburb is not covered
- [x] 4.3 `OrderModal.vue`: add `ContactWidget mode="hint"` near payment/notes area
- [x] 4.4 `PaymentSuccessView.vue`: add `ContactWidget mode="card"` showing WeChat + WhatsApp
- [x] 4.5 `SiteFooter.vue`: add `ContactWidget mode="card"` as "联系与关注" section
- [x] 4.6 Add contact info below FAQ section (in relevant component or HomeView)

## 5. Verification

- [x] 5.1 Verify admin can upload QR codes and they display on frontend
- [x] 5.2 Verify all 6 contact locations render correctly
- [x] 5.3 Run `npm run build` to confirm no errors

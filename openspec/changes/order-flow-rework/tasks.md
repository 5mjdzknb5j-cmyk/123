## 1. Backend: Order Model & Migration

- [x] 1.1 Add new fields to `models/order.py`: `email` (String, required), `unit_number` (String, nullable), `street_address` (String, nullable), `postcode` (String, nullable), `state` (String, nullable), `country` (String, nullable), `drink_choice` (String, default "water")
- [x] 1.2 Create migration script `migrations/005_order_flow_fields.sql` to add new columns to the orders table
- [x] 1.3 Update `migrate_all.sh` to include new migration

## 2. Backend: Schema & Validation

- [x] 2.1 Update `OrderCreateRequest` in `schemas/public.py`: add email (required), unit_number, street_address, postcode, state, country, drink_choice fields; make delivery_note required
- [x] 2.2 Add Australian phone number validation regex to the phone field validator (support +61, 04xx, 1xx Chinese formats, allow spaces/hyphens)
- [x] 2.3 Update `create_order` in `routers/public.py` to persist new fields

## 3. Backend: Google Places Config

- [x] 3.1 Add `GOOGLE_PLACES_API_KEY` to `config.py` settings
- [x] 3.2 Add `VITE_GOOGLE_PLACES_API_KEY` to frontend `.env.example`

## 4. Frontend: Address Search Component

- [x] 4.1 Create `AddressSearch.vue` component wrapping Google Places Autocomplete widget
- [x] 4.2 Implement address parsing: extract street_address, suburb, postcode, state, country from Place result
- [x] 4.3 Implement fallback to manual input when API key is missing
- [x] 4.4 Add "地址搜不到？联系微信客服 fanshifu2026" hint

## 5. Frontend: Order Modal 10-Step Rework

- [x] 5.1 Restructure `OrderModal.vue` step system: 10 internal steps mapped to 4 visible groups (套餐/信息/配送/支付)
- [x] 5.2 Step 1: Plan selection (reuse existing plan cards)
- [x] 5.3 Step 2: Delivery week selection (reuse existing cycle picker, enhance for monthly multi-week selection)
- [x] 5.4 Step 3: Contact info form — name, phone, email, WeChat all required; phone validation with AU format support
- [x] 5.5 Step 4: Address search using `AddressSearch.vue`, display parsed fields for confirmation
- [x] 5.6 Step 5: Unit/Apartment supplementary input (optional, can skip)
- [x] 5.7 Step 6: Delivery notes textarea — required, with placeholder text and error message
- [x] 5.8 Step 7: Placement photo upload (optional, strong prompt to upload)
- [x] 5.9 Step 8: Drink/beverage choice radio buttons (水/饮品 default, 换汤, 无所谓)
- [x] 5.10 Step 9: Payment method + order summary (show all collected info: plan, weeks, contact, address, notes, drink, total)
- [x] 5.11 Step 10: Success page with order details, reheating instructions, WeChat customer service

## 6. Frontend: Step Navigation

- [x] 6.1 Implement step bar showing 4 groups with active state highlighting
- [x] 6.2 Implement back navigation: clicking completed steps navigates back with data preserved
- [x] 6.3 Implement forward validation: each step validates before allowing next

## 7. Backend: Admin Display

- [x] 7.1 Update admin `OrdersView.vue` to display new fields (email, unit_number, street_address, drink_choice) in order detail dialog
- [x] 7.2 Update admin delivery list to include new address fields

## 8. Verification

- [x] 8.1 Test complete 10-step flow end-to-end with Google Places address selection
- [x] 8.2 Test fallback when Google Places API key is missing
- [x] 8.3 Test AU and CN phone number formats accepted
- [x] 8.4 Run `npm run build` to confirm no errors

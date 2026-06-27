## 1. Backend: Referral System

- [x] 1.1 Create `models/referral.py` with `ReferralCode` (user_id, code, created_at) and `ReferralRecord` (referrer_user_id, referee_order_no, referee_name, status, reward_amount, created_at) models
- [x] 1.2 Update `models/__init__.py` to export new models
- [x] 1.3 Create migration script `migrations/007_referral_system.sql` to create `referral_codes` and `referral_records` tables
- [x] 1.4 Add referral code auto-generation on user registration in `routers/auth.py`
- [x] 1.5 Add `GET /api/auth/referral` endpoint to return user's referral code and stats
- [x] 1.6 Add `POST /api/auth/referral/validate` endpoint to validate a referral code
- [x] 1.7 Update `create_order` in `routers/public.py` to accept optional `referral_code` field and create referral record

## 2. Backend: Benefits API

- [x] 2.1 Add `GET /api/auth/benefits` endpoint returning user's redeem codes, referral rewards, compensation credits
- [x] 2.2 Add `GET /api/auth/monthly-card` endpoint returning monthly plan status (total/used/remaining/paused weeks)

## 3. Backend: Admin Referral

- [x] 3.1 Add `GET /api/admin/referrals` endpoint to list referral records with stats
- [x] 3.2 Add `PATCH /api/admin/referrals/{id}` endpoint to mark referral as rewarded

## 4. Frontend: Mobile Tab Bar

- [x] 4.1 Create `MobileTabBar.vue` with 5 tabs (首页/菜单/预约/客服/我的), only visible on <=768px
- [x] 4.2 Style 预约 tab as visually prominent (larger/elevated)
- [x] 4.3 Implement tab actions: home navigation, menu scroll, order modal trigger, contact selector popup, user center navigation (with login check)
- [x] 4.4 Add `MobileTabBar` to `App.vue`, hide on admin routes
- [x] 4.5 Add `padding-bottom` to main content area to prevent tab bar from obscuring content

## 5. Frontend: User Center Expansion

- [x] 5.1 Create user center layout with tabs/sections: 当前订单, 我的月卡, 我的权益, 我的地址, 联系客服
- [x] 5.2 Create `MyMonthlyCardView.vue` showing active monthly card status (week-by-week progress, remaining weeks, pause controls)
- [x] 5.3 Create `MyBenefitsView.vue` showing: 兑换码 list, 推荐奖励 (referral code + stats), 补偿抵扣 balance, 抵扣券 list
- [x] 5.4 Update `router/index.ts` to add new routes: `/my/monthly-card`, `/my/benefits`
- [x] 5.5 Update page headers to use "我的饭师傅" branding

## 6. Frontend: Referral Code UI

- [x] 6.1 In MyBenefitsView, display user's referral code with copy-to-clipboard button
- [x] 6.2 In OrderModal, add separate "推荐码" optional input field (distinct from 兑换码)
- [x] 6.3 Implement referral code validation on input (show referrer name if valid)

## 7. Admin: Referral Management

- [x] 7.1 Create `ReferralsView.vue` in admin views showing referral list and stats
- [x] 7.2 Add route and sidebar item for referral management in admin

## 8. Verification

- [x] 8.1 Test mobile tab bar visibility on different screen sizes
- [x] 8.2 Test referral flow: generate code → share → order with code → admin review
- [x] 8.3 Test monthly card view with active/no orders
- [x] 8.4 Run `npm run build` to confirm no errors

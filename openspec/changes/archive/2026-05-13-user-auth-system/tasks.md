## 1. Database Schema & Migration

- [x] 1.1 Add fields to User model (`google_sub`, `apple_sub`, `email`, `avatar_url`, `last_login`) in `backend/app/models/user.py`
- [x] 1.2 Create SmsCode model in `backend/app/models/sms_code.py` with fields: id, phone, code, expires_at, used, created_at
- [x] 1.3 Create SmsConfig model in `backend/app/models/sms_config.py` with fields: id, provider, credentials (encrypted JSON), sign_name, template_id, is_active, updated_at, updated_by
- [x] 1.4 Export SmsCode and SmsConfig in `backend/app/models/__init__.py`
- [x] 1.5 Write SQL migration script `backend/migrations/001_user_auth.sql` (ALTER TABLE users + CREATE TABLE sms_codes + CREATE TABLE sms_config)
- [x] 1.6 Run migration against local dev database

## 2. Backend Config & Dependencies

- [x] 2.1 Add OAuth config fields to `backend/app/config.py`: SMS_PROVIDER (bootstrap default), GOOGLE_CLIENT_ID, APPLE_SERVICE_ID, APPLE_TEAM_ID
- [x] 2.2 Add default value to `.env`: SMS_PROVIDER=dry_run
- [x] 2.3 Update `backend/requirements.txt` with twilio, alibabacloud-dysmsapi20170525, tencentcloud-sdk-python-sms, google-auth, pyjwt, cryptography, requests

## 3. SMS Provider Abstraction Layer

- [x] 3.1 Create `backend/app/sms/base.py` with `SmsProvider` abstract base class (accepts credentials dict in __init__)
- [x] 3.2 Create `backend/app/sms/dry_run.py` — DryRunProvider that logs to stdout
- [x] 3.3 Create `backend/app/sms/twilio_provider.py` — TwilioProvider reading account_sid/auth_token/phone_from from credentials dict
- [x] 3.4 Create `backend/app/sms/aliyun_provider.py` — AliyunProvider reading access_key_id/access_key_secret from credentials dict + sign_name/template_id from config
- [x] 3.5 Create `backend/app/sms/tencent_provider.py` — TencentProvider reading secret_id/secret_key/app_id from credentials dict + sign_name/template_id from config
- [x] 3.6 Create `backend/app/sms/crypto.py` — Fernet encrypt/decrypt helpers using JWT_SECRET as key derivation source
- [x] 3.7 Create `backend/app/sms/__init__.py` — factory `get_sms_provider(db)` reads sms_config table (active row), decrypts credentials, instantiates provider; falls back to DryRun if no active config

## 4. Admin SMS Config Management

- [x] 4.1 Implement `GET /api/admin/sms-config` — list all configs with masked credentials (show only last 4 chars of secrets)
- [x] 4.2 Implement `POST /api/admin/sms-config` — create/update provider config, encrypt credentials before saving
- [x] 4.3 Implement `PATCH /api/admin/sms-config/{id}/activate` — activate one provider, deactivate all others
- [x] 4.4 Implement `POST /api/admin/sms-config/test` — send test SMS using active provider
- [x] 4.5 Create admin frontend page `frontend/src/views/admin/SmsConfigView.vue` — provider list with status badges, credential form, activate button, test send button
- [x] 4.6 Add `/admin/sms-config` route and sidebar entry in admin layout

## 5. Backend Auth Module

- [x] 5.1 Add `get_current_user` dependency to `backend/app/auth.py` — verify JWT with `type == "user"`
- [x] 5.2 Add phone number normalization utility (E.164 format) in `backend/app/utils.py`
- [x] 5.3 Create request/response schemas in `backend/app/schemas/user_auth.py` (SmsSendRequest, SmsVerifyRequest, GoogleLoginRequest, AppleLoginRequest, UserProfileResponse, UserUpdateRequest)

## 6. SMS Login API (Phase 1)

- [x] 6.1 Create `backend/app/routers/auth.py` with `APIRouter(prefix="/api/auth")`
- [x] 6.2 Implement `POST /api/auth/sms/send` — rate limiting (60s + 10/day), code generation, cleanup expired codes, call send_sms (pass db session for config lookup)
- [x] 6.3 Implement `POST /api/auth/sms/verify` — code validation, brute force protection (5 attempts/15min), user upsert, JWT issuance
- [x] 6.4 Implement `GET /api/auth/me` — return user profile (requires get_current_user)
- [x] 6.5 Implement `PUT /api/auth/me` — update user profile fields
- [x] 6.6 Implement `GET /api/auth/orders` — return user's orders by JWT-identified phone
- [x] 6.7 Register auth router in `backend/app/main.py`

## 7. Google Sign-In (Phase 2)

- [x] 7.1 Implement `POST /api/auth/google` — verify Google ID Token via google-auth, user upsert (google_sub → email fallback → new user), JWT issuance
- [x] 7.2 Add GOOGLE_CLIENT_ID validation and 5s timeout for Google API calls

## 8. Apple Sign In (Phase 3)

- [x] 8.1 Implement `POST /api/auth/apple` — fetch Apple JWKS, verify ID Token via pyjwt, user upsert (apple_sub → email fallback → new user), handle private relay email
- [x] 8.2 Add APPLE_SERVICE_ID/APPLE_TEAM_ID validation and 5s timeout

## 9. Frontend User Store & API

- [x] 9.1 Create `frontend/src/api/userAuth.ts` — sendSms, verifySms, googleLogin, appleLogin, getProfile, updateProfile, getMyOrders
- [x] 9.2 Create `frontend/src/stores/user.ts` — userStore with token, userInfo, isLoggedIn, login/logout actions
- [x] 9.3 Update `frontend/src/api/client.ts` — axios interceptor to attach user_token for /api/auth/* requests; handle 401 clearing user session

## 10. Frontend LoginModal Rework

- [x] 10.1 Remove WeChat login button from LoginModal
- [x] 10.2 Implement SMS login form (phone input + country code, send code button with 60s countdown, code input + verify button)
- [x] 10.3 Wire SMS form to userStore.sendSmsCode / verifySmsCode
- [x] 10.4 Add Google Sign-In button with Google Identity Services SDK integration
- [x] 10.5 Add Apple Sign In button with Apple JS SDK integration
- [x] 10.6 Handle login success: close modal, refresh user info, show success notification

## 11. Frontend Routing & Navigation

- [x] 11.1 Add routes `/my/orders` and `/my/profile` with `meta: { requiresUser: true }` in router/index.ts
- [x] 11.2 Add router guard for `requiresUser` — open LoginModal if not logged in, redirect after login
- [x] 11.3 Update CapsuleNav: show "登录" button when not logged in, show user name/phone + dropdown (我的订单, 我的资料, 退出登录) when logged in

## 12. Frontend User Pages

- [x] 12.1 Create `frontend/src/views/MyOrdersView.vue` — order list with order_no, plan_name, cycle_name, amount, status, created_at; empty state
- [x] 12.2 Create `frontend/src/views/MyProfileView.vue` — profile form with name, phone (readonly), email, suburb, address, default_note; save button

## 13. Email Login

- [x] 13.1 Create EmailCode model in `backend/app/models/email_code.py`, export in `__init__.py`
- [x] 13.2 Write and run migration `backend/migrations/002_email_codes.sql`
- [x] 13.3 Create `backend/app/email.py` — SMTP email sender with DryRun fallback, reads config from sms_config (provider=email)
- [x] 13.4 Add schemas `EmailSendRequest`, `EmailVerifyRequest` in `backend/app/schemas/user_auth.py`
- [x] 13.5 Implement `POST /api/auth/email/send` and `POST /api/auth/email/verify` in auth router
- [x] 13.6 Add email provider type to admin sms-config API whitelist
- [x] 13.7 Add email SMTP credential fields to admin SmsConfigView.vue
- [x] 13.8 Add `sendEmailCode`, `verifyEmailCode` to frontend userAuth API and userStore
- [x] 13.9 Add email login form tab to LoginModal.vue
- [x] 13.10 Add `/api/auth/email/*` to axios public auth paths

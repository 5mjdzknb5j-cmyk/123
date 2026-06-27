## ADDED Requirements

### Requirement: User JWT authentication middleware
The system SHALL provide a `get_current_user` FastAPI dependency that extracts and validates user JWT from the Authorization header. It MUST verify `type == "user"` in the payload and reject admin tokens.

#### Scenario: Valid user token
- **WHEN** a request carries a valid JWT with `type: "user"` in the Authorization header
- **THEN** `get_current_user` returns the decoded payload containing `sub` (user ID) and `type`

#### Scenario: Admin token rejected
- **WHEN** a request carries a valid JWT with `role: "admin"` but no `type: "user"`
- **THEN** `get_current_user` raises HTTP 401

#### Scenario: Missing or invalid token
- **WHEN** a request has no Authorization header or an expired/invalid JWT
- **THEN** `get_current_user` raises HTTP 401 with `{ detail: "未授权" }`

### Requirement: Get user profile
The system SHALL provide `GET /api/auth/me` that returns the authenticated user's profile information.

#### Scenario: Authenticated user fetches profile
- **WHEN** an authenticated user sends `GET /api/auth/me`
- **THEN** system returns `{ ok: true, data: { id, phone, name, email, avatar_url, suburb, address, default_note, total_orders, total_spent, created_at } }`

#### Scenario: Unauthenticated request
- **WHEN** a request without a valid user JWT sends `GET /api/auth/me`
- **THEN** system returns HTTP 401

### Requirement: Update user profile
The system SHALL provide `PUT /api/auth/me` that allows the authenticated user to update their profile fields.

#### Scenario: Update name and address
- **WHEN** an authenticated user sends `PUT /api/auth/me` with `{ name: "张三", suburb: "Burwood", address: "1 Railway Pde" }`
- **THEN** system updates the corresponding User record and returns `{ ok: true, data: <updated user> }`

#### Scenario: Partial update
- **WHEN** an authenticated user sends only `{ name: "李四" }` without other fields
- **THEN** system updates only `name`, leaving other fields unchanged

### Requirement: User token stored separately from admin token
The frontend SHALL store user JWT in `localStorage` under key `user_token`, completely separate from admin JWT stored under `admin_token`.

#### Scenario: Both tokens coexist
- **WHEN** a user is logged in and an admin is also logged in on the same browser
- **THEN** `user_token` and `admin_token` exist independently in localStorage; user routes use `user_token`, admin routes use `admin_token`

#### Scenario: User logout clears only user token
- **WHEN** user logs out
- **THEN** only `user_token` and related user data are removed from localStorage; `admin_token` is unaffected

### Requirement: Axios interceptor for user routes
The frontend axios client SHALL attach `user_token` as Bearer token for requests to `/api/auth/*` endpoints (excluding `/api/auth/sms/send` and `/api/auth/sms/verify`).

#### Scenario: Authenticated API call
- **WHEN** an authenticated user's request goes to `/api/auth/me`
- **THEN** axios interceptor adds `Authorization: Bearer <user_token>` header

#### Scenario: Public auth endpoints
- **WHEN** a request goes to `/api/auth/sms/send` or `/api/auth/sms/verify`
- **THEN** axios interceptor does NOT add any Authorization header

#### Scenario: User token expired
- **WHEN** a user API call returns HTTP 401
- **THEN** frontend clears `user_token` from localStorage and shows the LoginModal

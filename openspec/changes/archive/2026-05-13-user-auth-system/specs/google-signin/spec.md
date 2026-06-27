## ADDED Requirements

### Requirement: Google Sign-In backend verification
The system SHALL accept a Google ID Token at `POST /api/auth/google` and verify it using `google-auth` library against the configured `GOOGLE_CLIENT_ID`.

#### Scenario: Successful Google login - new user
- **WHEN** user submits a valid Google ID Token and no User exists with matching `google_sub`
- **THEN** system creates a new User with `google_sub`, `email`, `name`, and `avatar_url` from the token claims, issues a user JWT, and returns `{ ok: true, data: { token, user } }`

#### Scenario: Successful Google login - existing user by google_sub
- **WHEN** user submits a valid Google ID Token and a User exists with matching `google_sub`
- **THEN** system updates `last_login`, issues a user JWT, and returns the user data

#### Scenario: Successful Google login - link by email
- **WHEN** user submits a valid Google ID Token, no User matches `google_sub`, but a User exists with matching `email`
- **THEN** system sets `google_sub` on the existing User, updates `last_login`, and returns JWT + user data

#### Scenario: Invalid Google ID Token
- **WHEN** user submits an expired, tampered, or invalid Google ID Token
- **THEN** system returns `{ ok: false, msg: "Google 登录验证失败" }`

#### Scenario: Google API unreachable
- **WHEN** Google's token verification endpoint is unreachable (timeout > 5s)
- **THEN** system returns `{ ok: false, msg: "Google 登录暂时不可用，请稍后再试" }`

### Requirement: Google Sign-In frontend integration
The frontend SHALL integrate Google Identity Services SDK to obtain the ID Token and send it to the backend.

#### Scenario: User clicks Google login button
- **WHEN** user clicks the Google login button in LoginModal
- **THEN** frontend triggers Google One Tap or Sign-In popup, obtains the `credential` (ID Token), and sends it to `POST /api/auth/google`

#### Scenario: User cancels Google popup
- **WHEN** user closes the Google Sign-In popup without selecting an account
- **THEN** frontend shows no error and returns to the LoginModal

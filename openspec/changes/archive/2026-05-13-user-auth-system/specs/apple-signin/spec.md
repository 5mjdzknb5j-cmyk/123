## ADDED Requirements

### Requirement: Apple Sign In backend verification
The system SHALL accept an Apple ID Token at `POST /api/auth/apple` and verify it using `pyjwt` + `cryptography` against Apple's public JWKS endpoint (`https://appleid.apple.com/auth/keys`).

#### Scenario: Successful Apple login - new user
- **WHEN** user submits a valid Apple ID Token and no User exists with matching `apple_sub`
- **THEN** system creates a new User with `apple_sub` and `email` (if provided by Apple), issues a user JWT, and returns `{ ok: true, data: { token, user } }`

#### Scenario: Successful Apple login - existing user by apple_sub
- **WHEN** user submits a valid Apple ID Token and a User exists with matching `apple_sub`
- **THEN** system updates `last_login`, issues a user JWT, and returns the user data

#### Scenario: Successful Apple login - link by email
- **WHEN** user submits a valid Apple ID Token, no User matches `apple_sub`, but a User exists with matching `email`
- **THEN** system sets `apple_sub` on the existing User, updates `last_login`, and returns JWT + user data

#### Scenario: Invalid Apple ID Token
- **WHEN** user submits an expired, tampered, or invalid Apple ID Token
- **THEN** system returns `{ ok: false, msg: "Apple 登录验证失败" }`

#### Scenario: Apple hides email (private relay)
- **WHEN** Apple returns a private relay email (e.g., `xxx@privaterelay.appleid.com`)
- **THEN** system stores the relay email as-is in `User.email` and does NOT attempt email-based linking

### Requirement: Apple Sign In frontend integration
The frontend SHALL integrate Apple JS SDK to trigger Apple Sign In and obtain the ID Token.

#### Scenario: User clicks Apple login button
- **WHEN** user clicks the Apple login button in LoginModal
- **THEN** frontend triggers Apple Sign In popup, obtains the `id_token` from the authorization response, and sends it to `POST /api/auth/apple`

#### Scenario: User cancels Apple popup
- **WHEN** user closes the Apple Sign In popup without authorizing
- **THEN** frontend shows no error and returns to the LoginModal

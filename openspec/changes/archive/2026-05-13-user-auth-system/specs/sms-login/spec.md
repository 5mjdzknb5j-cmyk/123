## ADDED Requirements

### Requirement: Send SMS verification code
The system SHALL accept a phone number and send a 6-digit verification code via SMS. The code SHALL be valid for 5 minutes. The system SHALL store the code in the `sms_codes` table with an `expires_at` timestamp.

#### Scenario: Successful code send
- **WHEN** user submits a valid phone number to `POST /api/auth/sms/send`
- **THEN** system generates a 6-digit random code, stores it in `sms_codes`, sends it via the configured SMS provider, and returns `{ ok: true, msg: "验证码已发送" }`

#### Scenario: Rate limit - too frequent
- **WHEN** user requests a code for the same phone number within 60 seconds of the last request
- **THEN** system returns `{ ok: false, msg: "请求过于频繁，请60秒后再试" }` without sending SMS

#### Scenario: Rate limit - daily cap
- **WHEN** user has already received 10 codes for the same phone number in the current calendar day
- **THEN** system returns `{ ok: false, msg: "今日验证码次数已达上限" }` without sending SMS

#### Scenario: Invalid phone format
- **WHEN** user submits a phone number that does not match Australian (`04xxxxxxxx`, `+614xxxxxxxx`) or Chinese (`1xxxxxxxxxx`, `+861xxxxxxxxxx`) format
- **THEN** system returns `{ ok: false, msg: "手机号格式不正确" }`

### Requirement: Verify SMS code and issue user JWT
The system SHALL verify the submitted code against the `sms_codes` table and issue a user JWT upon success. The verified code SHALL be marked as `used=True`.

#### Scenario: Successful verification - existing user
- **WHEN** user submits a valid phone + code to `POST /api/auth/sms/verify` and a User with that phone already exists
- **THEN** system marks code as used, updates `User.last_login`, issues a JWT with `{ sub: user.id, type: "user" }` (7-day expiry), and returns `{ ok: true, data: { token, user: { id, phone, name, ... } } }`

#### Scenario: Successful verification - new user
- **WHEN** user submits a valid phone + code and no User exists with that phone
- **THEN** system creates a new User record with the phone number, issues a JWT, and returns the same response structure

#### Scenario: Wrong or expired code
- **WHEN** user submits an incorrect code or a code that has expired
- **THEN** system returns `{ ok: false, msg: "验证码错误或已过期" }`

#### Scenario: Brute force protection
- **WHEN** user submits 5 consecutive wrong codes for the same phone number within 15 minutes
- **THEN** system returns `{ ok: false, msg: "错误次数过多，请15分钟后再试" }` and rejects further attempts for that phone for 15 minutes

### Requirement: Phone number normalization
The system SHALL normalize all phone numbers to E.164 format before storage and comparison.

#### Scenario: Australian local format
- **WHEN** user submits phone `0412345678`
- **THEN** system normalizes to `+61412345678` before storing and querying

#### Scenario: Chinese local format
- **WHEN** user submits phone `13800138000`
- **THEN** system normalizes to `+8613800138000` before storing and querying

#### Scenario: Already E.164 format
- **WHEN** user submits phone `+61412345678`
- **THEN** system stores as-is

### Requirement: Cleanup expired codes
The system SHALL delete expired and used verification codes for a phone number when a new code is requested, preventing table bloat.

#### Scenario: Cleanup on send
- **WHEN** a new code is requested for a phone number
- **THEN** system deletes all rows in `sms_codes` WHERE `phone=? AND (expires_at < now() OR used=True)` before inserting the new code

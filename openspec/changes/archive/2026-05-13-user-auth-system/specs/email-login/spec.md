## ADDED Requirements

### Requirement: Send email verification code
The system SHALL accept an email address and send a 6-digit verification code via SMTP email. The code SHALL be valid for 5 minutes. The system SHALL store the code in the `email_codes` table.

#### Scenario: Successful email code send
- **WHEN** user submits a valid email to `POST /api/auth/email/send`
- **THEN** system generates a 6-digit code, stores it, sends a styled HTML email with the code, and returns `{ ok: true, msg: "验证码已发送到邮箱" }`

#### Scenario: Rate limit - too frequent
- **WHEN** user requests a code for the same email within 60 seconds
- **THEN** system returns `{ ok: false, msg: "请求过于频繁，请60秒后再试" }`

#### Scenario: Rate limit - daily cap
- **WHEN** email has received 10 codes in the current day
- **THEN** system returns `{ ok: false, msg: "今日验证码次数已达上限" }`

#### Scenario: Invalid email format
- **WHEN** user submits an invalid email format
- **THEN** system returns `{ ok: false, msg: "邮箱格式不正确" }`

### Requirement: Verify email code and issue user JWT
The system SHALL verify the submitted code against `email_codes` table and issue a user JWT upon success.

#### Scenario: Successful verification - existing user
- **WHEN** user submits valid email + code and a User with matching email exists
- **THEN** system marks code used, updates `last_login`, issues JWT, returns token + user

#### Scenario: Successful verification - new user
- **WHEN** user submits valid email + code and no User has that email
- **THEN** system creates new User with email, issues JWT, returns token + user

#### Scenario: Wrong or expired code
- **WHEN** user submits incorrect or expired code
- **THEN** system returns `{ ok: false, msg: "验证码错误或已过期" }`

### Requirement: Email SMTP provider via admin config
The system SHALL send emails via SMTP, with configuration managed in admin UI (under `sms_config` table with `provider=email`). Credentials include smtp_host, smtp_port, smtp_user, smtp_pass, from_addr.

#### Scenario: No SMTP configured
- **WHEN** no email provider is configured in sms_config
- **THEN** system falls back to DryRun mode, logging the code to stdout

#### Scenario: SMTP configured
- **WHEN** admin has configured email provider with valid SMTP credentials
- **THEN** system sends HTML email via SMTP with a styled verification code template

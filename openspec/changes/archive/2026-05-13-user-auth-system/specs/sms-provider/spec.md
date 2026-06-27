## ADDED Requirements

### Requirement: SMS provider abstraction layer
The system SHALL provide a pluggable SMS sending interface via `backend/app/sms/` package. All SMS sending in the application MUST go through this abstraction. The active provider and its credentials SHALL be stored in the `sms_config` database table and manageable through the admin management interface.

#### Scenario: Provider selection via database config
- **WHEN** `sms_config` table has a row with `provider` set to `twilio`, `aliyun`, `tencent`, or `dry_run` and `is_active=True`
- **THEN** the corresponding provider implementation is instantiated with credentials from that row

#### Scenario: No active config in database
- **WHEN** `sms_config` table has no active row, or the table is empty
- **THEN** the system falls back to `DryRunProvider` (safe default for development)

#### Scenario: Fallback to .env on startup
- **WHEN** the application starts and `sms_config` table has no rows
- **THEN** if `SMS_PROVIDER` is set in `.env`, the system uses it as a bootstrap default; admin can then override via UI

### Requirement: sms_config database table
The system SHALL store SMS provider configuration in a `sms_config` table with fields: id, provider (twilio/aliyun/tencent/dry_run), credentials (JSON text, encrypted at rest), sign_name, template_id, is_active (boolean), updated_at, updated_by.

#### Scenario: Single active provider
- **WHEN** admin activates a provider
- **THEN** the previously active provider is deactivated; only one row SHALL have `is_active=True` at any time

#### Scenario: Credentials storage
- **WHEN** admin saves provider credentials (API keys, secrets)
- **THEN** credentials are stored as a JSON object in the `credentials` column, encrypted using Fernet symmetric encryption with `JWT_SECRET` as the key derivation source

### Requirement: SmsProvider abstract base class
The system SHALL define an abstract base class `SmsProvider` with method `async send_code(phone: str, code: str) -> bool`. All provider implementations MUST inherit from this class and accept a credentials dict in `__init__`.

#### Scenario: Interface contract
- **WHEN** a new SMS provider is added
- **THEN** it MUST implement `__init__(self, credentials: dict)` and `async send_code(phone, code)` returning `True` on success and raising an exception on failure

### Requirement: Twilio provider
The system SHALL implement `TwilioProvider` using the Twilio Python SDK. It SHALL read `account_sid`, `auth_token`, and `phone_from` from the credentials dict.

#### Scenario: Successful send via Twilio
- **WHEN** Twilio is the active provider with valid credentials in `sms_config`
- **THEN** system sends SMS via `twilio.rest.Client.messages.create()` with message body containing the verification code

#### Scenario: Twilio API failure
- **WHEN** Twilio API returns an error (invalid credentials, insufficient balance, etc.)
- **THEN** provider raises an exception, and the auth router returns `{ ok: false, msg: "短信发送失败，请稍后再试" }`

### Requirement: Alibaba Cloud SMS provider
The system SHALL implement `AliyunProvider` using `alibabacloud-dysmsapi20170525`. It SHALL read `access_key_id`, `access_key_secret` from credentials dict, and `sign_name`, `template_id` from the sms_config row.

#### Scenario: Successful send via Aliyun
- **WHEN** Aliyun is the active provider with valid credentials
- **THEN** system sends SMS via Aliyun API with template variable `{"code": "<6-digit-code>"}`

### Requirement: Tencent Cloud SMS provider
The system SHALL implement `TencentProvider` using `tencentcloud-sdk-python-sms`. It SHALL read `secret_id`, `secret_key`, `app_id` from credentials dict, and `sign_name`, `template_id` from the sms_config row.

#### Scenario: Successful send via Tencent
- **WHEN** Tencent is the active provider with valid credentials
- **THEN** system sends SMS via Tencent Cloud SMS API with template parameter `[code]`

### Requirement: DryRun provider for development
The system SHALL implement `DryRunProvider` that logs the verification code to stdout instead of sending a real SMS. This is the default provider when no active config exists.

#### Scenario: DryRun logging
- **WHEN** DryRun is the active provider (or no config exists) and a code is sent
- **THEN** system logs `[DryRun SMS] phone=+61412345678 code=123456` to stdout and returns `True`

### Requirement: Admin SMS config management API
The system SHALL provide admin API endpoints for managing SMS provider configuration, protected by `get_current_admin`.

#### Scenario: List SMS configs
- **WHEN** admin sends `GET /api/admin/sms-config`
- **THEN** system returns all sms_config rows (credentials are masked — only show last 4 chars of secrets)

#### Scenario: Create or update SMS config
- **WHEN** admin sends `POST /api/admin/sms-config` with `{ provider, credentials, sign_name, template_id }`
- **THEN** system encrypts credentials, upserts the row for that provider, and returns `{ ok: true }`

#### Scenario: Activate a provider
- **WHEN** admin sends `PATCH /api/admin/sms-config/{id}/activate`
- **THEN** system sets `is_active=True` on that row and `is_active=False` on all other rows

#### Scenario: Test SMS send
- **WHEN** admin sends `POST /api/admin/sms-config/test` with `{ phone }` using the currently active provider
- **THEN** system sends a test code to the specified phone and returns the result (success or error message)

### Requirement: Admin SMS config UI page
The admin frontend SHALL provide a settings page for managing SMS providers, accessible from the admin sidebar.

#### Scenario: View config page
- **WHEN** admin navigates to `/admin/sms-config`
- **THEN** page shows a list of configured providers with status badges (active/inactive), and a form to add/edit provider credentials

#### Scenario: Switch active provider
- **WHEN** admin clicks "启用" on a provider card
- **THEN** frontend calls activate API, refreshes the list, and shows success notification

#### Scenario: Test send from UI
- **WHEN** admin enters a phone number and clicks "发送测试短信"
- **THEN** frontend calls the test API and shows the result (success or error)

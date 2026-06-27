## ADDED Requirements

### Requirement: Australian phone number validation
The phone number field SHALL accept Australian mobile numbers in addition to Chinese mobile numbers. Supported formats: (1) 10-digit AU mobile starting with 04, (2) 11-digit AU mobile starting with 614, (3) international format +61 4XXXXXXXX, (4) 11-digit Chinese mobile starting with 1. Spaces and hyphens SHALL be allowed as separators.

#### Scenario: Valid Australian mobile number
- **WHEN** user enters "0412345678"
- **THEN** the phone field SHALL validate successfully

#### Scenario: Valid Australian international format
- **WHEN** user enters "+61 412 345 678"
- **THEN** the phone field SHALL validate successfully

#### Scenario: Valid Chinese mobile number
- **WHEN** user enters "13812345678"
- **THEN** the phone field SHALL validate successfully

#### Scenario: Invalid phone number
- **WHEN** user enters "12345"
- **THEN** the phone field SHALL show validation error "请输入有效的手机号（支持澳洲或中国手机号）"

### Requirement: Phone validation on both frontend and backend
Phone number validation SHALL be enforced on both frontend (before form submission) and backend (in the OrderCreateRequest schema). The backend SHALL strip spaces and hyphens before validation.

#### Scenario: Backend rejects invalid phone
- **WHEN** an API request to create order includes phone "12345"
- **THEN** the API SHALL return 422 validation error

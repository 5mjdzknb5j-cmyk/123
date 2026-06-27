## ADDED Requirements

### Requirement: Full profile editing
MyProfileView SHALL allow editing: name, email, phone (display only), wechat, default delivery note, and default placement image.

#### Scenario: User updates wechat
- **WHEN** user enters wechat nickname and clicks save
- **THEN** system calls `PUT /api/auth/me` with wechat field and shows success

#### Scenario: User updates default note
- **WHEN** user changes default delivery note
- **THEN** note is saved and will pre-fill in future orders

### Requirement: User model wechat field
Backend User model SHALL include a `wechat` VARCHAR(50) nullable field. `PUT /api/auth/me` and `GET /api/auth/me` SHALL include wechat.

#### Scenario: API returns wechat
- **WHEN** client calls `GET /api/auth/me`
- **THEN** response includes wechat field (null if not set)

### Requirement: Address management integration
MyProfileView SHALL display saved addresses with add/edit/delete/set-default operations, linked to the existing `/api/auth/addresses` endpoints.

#### Scenario: User adds a new address
- **WHEN** user clicks add address and fills suburb + address
- **THEN** address is saved and appears in the list

#### Scenario: User sets default address
- **WHEN** user clicks "设为默认" on an address
- **THEN** that address becomes default and is pre-filled in order form

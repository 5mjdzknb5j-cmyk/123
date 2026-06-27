## ADDED Requirements

### Requirement: Address input via Google Places Autocomplete
The order form SHALL provide an address search input powered by Google Places Autocomplete. Users SHALL NOT be able to submit an order with a manually typed address that was not selected from autocomplete suggestions.

#### Scenario: User searches for address
- **WHEN** user types in the address search field
- **THEN** Google Places Autocomplete suggestions SHALL appear
- **AND** suggestions SHALL be restricted to Australian addresses

#### Scenario: User selects an address
- **WHEN** user selects an address from the autocomplete suggestions
- **THEN** the system SHALL automatically parse and populate: street_address, suburb, postcode, state, country
- **AND** the parsed fields SHALL be displayed to the user for confirmation

#### Scenario: Address not found
- **WHEN** user cannot find their address in autocomplete results
- **THEN** the system SHALL display a message: "地址搜不到？联系微信客服 fanshifu2026"

### Requirement: Unit/Apartment supplementary field
After address selection, the system SHALL provide an optional text field for Unit / Apartment / Level / door number supplementary information.

#### Scenario: User adds unit number
- **WHEN** user enters "Unit 5" in the supplementary field after selecting "123 Main St, Parramatta"
- **THEN** the order SHALL store unit_number as "Unit 5" and the full formatted address SHALL include the unit info

### Requirement: Structured address storage
The Order model SHALL store address data in structured fields: street_address, suburb, postcode, state, country, unit_number. The legacy `address` field SHALL contain the full formatted address string for display. The legacy `suburb` field SHALL be populated from the parsed suburb.

#### Scenario: Order stored with parsed address
- **WHEN** an order is created with a Google Places selected address
- **THEN** the order record SHALL have populated street_address, suburb, postcode, state, country fields
- **AND** the `address` field SHALL contain the full formatted address including unit number if provided

### Requirement: Google Places API key configuration
The application SHALL load the Google Places API key from environment variable `VITE_GOOGLE_PLACES_API_KEY`. The key SHALL be restricted to specific domain referrers in Google Cloud Console.

#### Scenario: API key available
- **WHEN** the order form loads and `VITE_GOOGLE_PLACES_API_KEY` is configured
- **THEN** the Google Places Autocomplete widget SHALL initialize successfully

#### Scenario: API key missing
- **WHEN** the order form loads and `VITE_GOOGLE_PLACES_API_KEY` is not configured
- **THEN** the address field SHALL fall back to manual text input with a warning

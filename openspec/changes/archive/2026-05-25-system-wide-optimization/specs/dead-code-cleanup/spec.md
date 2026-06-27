## ADDED Requirements

### Requirement: Remove unused backend routes
The following backend routes SHALL be removed as they have no frontend callers:
- `/api/auth/referral` (GET)
- `/api/auth/benefits` (GET)
- `/api/auth/monthly-card` (GET)
- `/api/admin/drivers/*` (all CRUD)
- `/api/admin/referrals/*` (GET, PATCH)
- `/api/driver/*` (all routes)
- `/api/upload` (POST)
- `/api/payment/create-session` (POST, replaced by embedded payment)

#### Scenario: Removed route returns 404
- **WHEN** client calls a removed route (e.g., GET /api/auth/benefits)
- **THEN** server returns 404

### Requirement: Remove unused frontend components
The following Vue components SHALL be deleted from `frontend/src/components/`:
- `MobileTabBar.vue`
- `HowSteps.vue`
- `ScrollProgress.vue`
- `RedeemSection.vue`
- `FssSafetySection.vue`
- `MenuShareGenerator.vue`

#### Scenario: No imports of deleted components
- **WHEN** build runs after cleanup
- **THEN** no file imports any of the deleted components; build succeeds

### Requirement: Keep driver views with future-use marker
`DriverLoginView.vue` and `DriverTasksView.vue` SHALL remain but with a comment header marking them as future-use, not linked from any active route.

#### Scenario: Driver views exist but not routed
- **WHEN** checking router config
- **THEN** no active route points to driver views (routes commented out or removed)

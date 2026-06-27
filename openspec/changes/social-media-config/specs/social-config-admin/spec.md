## ADDED Requirements

### Requirement: Admin social media configuration page
The admin panel SHALL include a "社交媒体配置" page where admins can manage social media accounts and QR code images for WeChat, WhatsApp, and Xiaohongshu (小红书).

#### Scenario: Admin views social config page
- **WHEN** admin navigates to the social media config page
- **THEN** the page SHALL display editable fields for: WeChat ID, WeChat QR code image, WhatsApp contact name, WhatsApp QR code image, Xiaohongshu ID, Xiaohongshu display name, Xiaohongshu QR code image, and customer service hint text

#### Scenario: Admin uploads WeChat QR code
- **WHEN** admin uploads a new WeChat QR code image
- **THEN** the image SHALL be uploaded via `/api/upload` and the URL SHALL be saved to `site_content` with key `social_wechat_qr`

#### Scenario: Admin updates customer service hint
- **WHEN** admin edits the customer service hint text
- **THEN** the text SHALL be saved and reflected on all frontend locations that display the hint

### Requirement: Social media data stored in site_content
Social media configuration SHALL be stored in the `site_content` table using keys prefixed with `social_`: `social_wechat_id`, `social_wechat_qr`, `social_whatsapp_name`, `social_whatsapp_qr`, `social_xhs_id`, `social_xhs_name`, `social_xhs_qr`, `social_service_hint`.

#### Scenario: Content API returns social config
- **WHEN** frontend calls `GET /api/content`
- **THEN** the response SHALL include all `social_*` keys with their current values

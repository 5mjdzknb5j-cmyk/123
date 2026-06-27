## 1. Backend: Driver Model & Auth

- [x] 1.1 Create `models/driver.py` with Driver model: id, name, phone, password_hash, status (active/inactive), created_at
- [x] 1.2 Update `models/__init__.py` to export Driver model
- [x] 1.3 Create migration `migrations/008_driver_system.sql`: create `drivers` table, add `route_group` (VARCHAR), `stop_order` (INT), `assigned_driver_id` (INT FK) to `orders` table
- [x] 1.4 Create `routers/driver.py` with driver auth: POST `/api/driver/login` (phone + password ‚Ü?driver JWT)
- [x] 1.5 Add driver JWT dependency `get_current_driver` for driver-authenticated endpoints
- [x] 1.6 Register driver router in `main.py`

## 2. Backend: Driver Task API

- [x] 2.1 Add `GET /api/driver/tasks` endpoint: returns today's deliveries for the authenticated driver, ordered by stop_order, including customer_name, phone, address fields, delivery_note, placement_image, today's menu dishes, status
- [x] 2.2 Add `PATCH /api/driver/tasks/{order_id}/status` endpoint: driver marks delivery as delivered

## 3. Backend: Route Management API

- [x] 3.1 Add `PATCH /api/admin/orders/route-assign` endpoint: batch assign route_group and stop_order to selected orders
- [x] 3.2 Add `GET/POST /api/admin/drivers` endpoints: list and create drivers
- [x] 3.3 Add `PATCH /api/admin/drivers/{id}` endpoint: update driver info and status
- [x] 3.4 Add `POST /api/admin/delivery/assign-driver` endpoint: assign route group to driver for a date
- [x] 3.5 Add `GET /api/admin/delivery/export` endpoint: return CSV data with structured address fields

## 4. Frontend: Driver Page

- [x] 4.1 Create `DriverLoginView.vue`: phone + password login form, mobile-optimized
- [x] 4.2 Create `DriverTasksView.vue`: card list of today's tasks, ordered by stop_order
- [x] 4.3 Implement task card: stop number badge, customer name, phone (tel: link), full address, delivery notes, placement photo thumbnail, today's dishes, status button
- [x] 4.4 Implement photo lightbox: click thumbnail ‚Ü?full-screen overlay with close button
- [x] 4.5 Implement status update: "Â∑≤ÈÄÅËææ" button ‚Ü?PATCH API ‚Ü?update card UI
- [x] 4.6 Add driver routes to `router/index.ts`: `/driver/login`, `/driver/tasks`

## 5. Admin: Delivery Management Enhancement

- [x] 5.1 Update `DeliveryView.vue`: add route group tabs/sections (A, B, C, unassigned)
- [x] 5.2 Add drag-to-reorder or manual input for stop_order within each route group
- [x] 5.3 Add route group assignment dropdown/buttons per order or batch selection
- [x] 5.4 Add driver assignment dropdown per route group
- [x] 5.5 Add "ÂØºÂá∫ CSV" button that downloads Zeo-compatible CSV

## 6. Admin: Driver Management

- [x] 6.1 Create `DriversView.vue` in admin: list drivers, add new driver form, edit/deactivate
- [x] 6.2 Add admin route and sidebar item for driver management

## 7. Verification

- [x] 7.1 Test driver login ‚Ü?view tasks ‚Ü?mark delivered flow on mobile
- [x] 7.2 Test admin route assignment ‚Ü?driver sees assigned tasks
- [x] 7.3 Test CSV export with structured address fields
- [x] 7.4 Test photo lightbox on mobile
- [x] 7.5 Run `npm run build` to confirm no errors

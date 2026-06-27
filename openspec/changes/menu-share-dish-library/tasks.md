## 1. Backend: Dish Library

- [x] 1.1 Create `models/dish.py` with Dish model: id, name, category (main/secondary/vegetable/egg/tofu), spice_level (0-3), flavor_tags (JSON), description, status (active/archived), created_at
- [x] 1.2 Update `models/__init__.py` to export Dish model
- [x] 1.3 Create migration `migrations/009_dish_library.sql`: create `dishes` table; add `dish1_id` and `dish2_id` nullable FK columns to `menus` table
- [x] 1.4 Add admin CRUD endpoints in `routers/admin.py`: `GET /api/admin/dishes`, `POST /api/admin/dishes`, `PATCH /api/admin/dishes/{id}`, `DELETE /api/admin/dishes/{id}`
- [x] 1.5 Seed initial dishes from plan document (土豆炖牛�? 粉蒸排骨, 辣椒炒肉, 炒青�? 番茄炒蛋, 麻婆豆腐, etc.)

## 2. Backend: Menu Enhancement

- [x] 2.1 Update menu creation/update endpoints to accept optional `dish1_id` and `dish2_id` linking to dishes table
- [x] 2.2 Update menu GET response to include dish details (category, spice_level, tags) when dish IDs are linked

## 3. Admin: Dish Library Page

- [x] 3.1 Create `DishLibraryView.vue` in admin views with category tabs (主菜/次主�?素菜/蛋菜/豆腐), dish list per category, add/edit/archive actions
- [x] 3.2 Add dish form: name, category dropdown, spice level selector (0-3 chili icons), flavor tags input, description
- [x] 3.3 Register admin route `/admin/dish-library` and add sidebar navigation item

## 4. Admin: Menu Editor Enhancement

- [x] 4.1 Update `MenusView.vue`: replace dish1/dish2 text inputs with searchable dropdown that lists dishes from library (filterable by category)
- [x] 4.2 Keep manual text input as fallback option (toggle "从菜品库选择" / "手动输入")
- [x] 4.3 Implement pairing rule checker: validate current week's menu against rules and display non-blocking warning badges

## 5. Frontend: Menu Share Image

- [x] 5.1 Install `html2canvas` dependency: `npm install html2canvas`
- [x] 5.2 Create `MenuShareGenerator.vue` component: hidden HTML template rendering weekly menu in share-image format (title, Mon-Fri dishes, brand slogan, social info, QR codes)
- [x] 5.3 Implement "生成分享�? button on public menu section
- [x] 5.4 Implement image generation: render template �?html2canvas �?download as PNG
- [x] 5.5 Style share image template: white background, dark text, black/white/gray theme, no food photos

## 6. Verification

- [x] 6.1 Test dish CRUD in admin
- [x] 6.2 Test menu creation with dish picker from library
- [x] 6.3 Test pairing rule warnings display correctly
- [x] 6.4 Test share image generation and download on desktop and mobile
- [x] 6.5 Run `npm run build` to confirm no errors

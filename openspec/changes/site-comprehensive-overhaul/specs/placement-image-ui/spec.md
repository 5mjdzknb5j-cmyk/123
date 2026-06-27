## MODIFIED Requirements

### Requirement: Image upload accept attribute
ImageUploader 组件的 `<input type="file">` 的 accept 属性 SHALL 设置为 `"image/*"` 以确保移动端同时弹出拍照和相册选择。不得使用 `capture="camera"` 或 `capture="environment"` 限制为仅拍照。

#### Scenario: 移动端上传弹出选择器
- **WHEN** 移动端用户点击文件上传 input
- **THEN** 系统弹出包含"拍照"和"从相册选择"的选择器
- **THEN** 不单独限制为仅拍照模式

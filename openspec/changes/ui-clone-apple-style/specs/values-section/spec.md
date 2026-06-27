# values-section

## Summary
"为什么选饭师傅"模块，6 个独立色调卡片网格布局。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-award"></i> 为什么选饭师傅`（品牌色）
- 标题："真的好，才让你省心。"
- 副标题："不是外卖，不是预制菜——是一家持证商业厨房，每天为你现炒新鲜便当。"

### REQ-2: 6 个卡片
1. **商业厨房**（v-kitchen）：绿色渐变图标，tag "PROFESSIONAL KITCHEN"
2. **FSS 食品安全证书**（v-fss）：蓝色渐变图标，tag "NSW CERTIFIED"
3. **低油低盐**（v-health）：橙色渐变图标，tag "HEALTHY"
4. **每天送汤或饮品**（v-extra）：品牌色渐变图标，tag "DAILY BONUS"
5. **每周日 22:00 截单**（v-cutoff）：红色渐变图标，tag "SUN 10PM CUT-OFF"
6. **免费送上门**（v-delivery）：紫色渐变图标，tag "FREE DELIVERY"

### REQ-3: 卡片样式
- 白底、`--r-lg` 圆角、`--shadow-sm` 阴影
- 52×52 渐变圆角图标
- hover 上浮 3px + 阴影加深
- Tag 底色与模块色对应

### REQ-4: 网格布局
- 移动端：1 列
- ≥600px：2 列
- ≥900px：3 列

### REQ-5: Reveal 动画
- 每个卡片加 `reveal` 类，进入视口后触发 fade-up

## Acceptance Criteria
- 6 张卡片各自颜色正确
- 响应式布局正确
- Hover 动画流畅

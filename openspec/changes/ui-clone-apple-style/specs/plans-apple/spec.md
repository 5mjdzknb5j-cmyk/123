# plans-apple

## Summary
套餐卡片改为 Apple 风格蓝色周卡 + 黑金月卡。

## Requirements

### REQ-1: Section Header
- Eyebrow: `<i class="fas fa-bowl-food"></i> 套餐选择`
- 标题："选一份，开始好好吃饭。"
- 副标题居中

### REQ-2: 基础周计划卡片
- 背景渐变：白 → 浅蓝 `var(--c-plan-basic-bg)`
- 顶部 6px 蓝色色条
- 左上角 "BASIC" 标签（蓝底 pill）
- 56×56 蓝色渐变图标（日历图标）
- 标题"基础周计划"、描述"先试一周，5 个工作日的家常便当"
- 价格大字蓝色 + 货币/单位灰色
- 5 条 feature 列表（绿色 check 图标）
- 底部 "点击预约" 按钮（蓝底白字）

### REQ-3: 省心月卡卡片
- 背景：黑色渐变 `linear-gradient(160deg, #0A0A0B 0%, #1A1814 55%, #28221A 100%)`
- 顶部 6px 金色渐变色条
- 右上角 "推荐" 角标（金色渐变 pill）
- 左上角 "PREMIUM" 标签（金色描边 pill）
- 56×56 金色渐变图标（皇冠图标）
- 标题"省心月卡"金色渐变文字
- 价格金色渐变大字
- 节省金额 pill（金色半透明底 + 金色文字）
- 5 条 feature 列表（金色 check 图标，白色文字）
- 底部 "点击预约" 按钮（金色渐变底 + 黑字）
- 卡片右上角有微弱的金色 radial-gradient 光效

### REQ-4: 卡片交互
- hover 上浮 6px + shadow-xl + 边框高亮
- active 回弹 + 缩小
- CTA 按钮 hover 缩放

### REQ-5: 网格布局
- 移动端：1 列，最大宽度 760px 居中
- ≥720px：2 列

### REQ-6: 底部提示
- "已经有兑换码？预约时在支付页面输入即可抵扣"

## Acceptance Criteria
- 蓝色周卡和黑金月卡视觉效果与 webapp3 一致
- 金色渐变文字正确显示
- 月卡卡片高级感明显

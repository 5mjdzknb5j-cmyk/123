# footer-apple

## Summary
Footer 改为深色 4 列网格。

## Requirements

### REQ-1: 整体样式
- 深色背景 #1D1D1F，灰色文字 #A1A1A6
- padding 50px 上，30px 下

### REQ-2: 4 列布局
- 第 1 列（1.5fr）：品牌 logo + 名称 + 简介描述
- 第 2 列：套餐链接（基础周计划、省心月卡、每周菜单）
- 第 3 列：服务链接（关于我们、配送范围、常见问题、我的账号）
- 第 4 列：联系方式（微信号复制按钮、邮箱链接）
- 移动端：1 列堆叠

### REQ-3: 底部版权
- `border-top: 1px solid rgba(255,255,255,0.08)`
- 居中 12px 灰色版权文字

## Acceptance Criteria
- 深色底视觉正确
- 链接 hover 变白色
- 微信号可复制

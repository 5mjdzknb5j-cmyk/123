## MODIFIED Requirements

### Requirement: Payment page redeem code integration
支付步骤 SHALL 在在线支付选项旁增加"使用兑换码"选项。选择兑换码后进入兑换流程，兑换成功则跳过 Stripe 支付，订单金额显示为 $0。

#### Scenario: 选择兑换码支付
- **WHEN** 用户在支付步骤选择"使用兑换码"
- **THEN** Stripe 支付区域隐藏
- **THEN** 兑换码输入区域展开

#### Scenario: 兑换成功跳过 Stripe
- **WHEN** 兑换码验证成功且金额为 $0
- **THEN** 不调用 Stripe PaymentIntent
- **THEN** 订单直接标记为已支付（兑换码支付）
- **THEN** 跳转到完成页

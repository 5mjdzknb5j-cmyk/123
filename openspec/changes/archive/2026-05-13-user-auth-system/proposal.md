## Why

饭师傅小饭桌目前没有用户认证系统。LoginModal 只有四个空壳按钮，后端没有用户登录 API、没有用户 JWT。用户下单后无法查看自己的订单历史、无法管理地址和配送偏好。上线用户认证是后续做 Stripe 支付、订阅管理、个性化推送的前提。

## What Changes

- 新增用户 SMS 手机号验证码登录（Phase 1 MVP）
- 新增邮箱验证码登录（与 SMS 同流程，SMTP 发送）
- 新增 Google Sign-In OAuth 登录（Phase 2）
- 新增 Apple Sign In OAuth 登录（Phase 3）
- 移除微信登录按钮（不做微信登录）
- 新增 SMS 多平台抽象层（支持 Twilio / 阿里云 / 腾讯云，通过配置切换）
- 新增用户 JWT 签发与认证中间件（与管理员 JWT 共存，用 type 字段区分）
- User 表扩展字段（google_sub, apple_sub, email, avatar_url, last_login）
- 新增 sms_codes 表存储验证码
- 前端新增 userStore 管理用户登录态
- 前端 LoginModal 改造为实际可用的登录表单
- 新增"我的订单"和"我的资料"页面（需用户登录态）
- CapsuleNav 根据登录态展示用户信息

## Capabilities

### New Capabilities
- `sms-login`: 手机号 + SMS 验证码登录，含发送验证码、校验验证码、签发用户 JWT 的完整流程
- `email-login`: 邮箱 + 验证码登录，SMTP 发送验证码邮件，校验后签发用户 JWT
- `sms-provider`: SMS 发送多平台抽象层，支持 Twilio / 阿里云短信 / 腾讯云短信 / DryRun 开发模式，通过管理后台界面动态切换和配置（密钥加密存储在数据库）
- `google-signin`: Google Sign-In OAuth 登录，前端 Google Identity Services SDK + 后端 ID Token 验证
- `apple-signin`: Apple Sign In OAuth 登录，前端 Apple JS SDK + 后端 JWT 验证
- `user-session`: 用户 JWT 认证中间件、用户资料查询与更新 API、前端登录态管理与路由守卫
- `user-pages`: "我的订单"和"我的资料"前端页面

### Modified Capabilities

（无已有 spec 需要修改）

## Impact

- **数据库**: User 表新增 5 个字段；新建 sms_codes 表；需要迁移脚本
- **后端 API**: 新增 `/api/auth/*` 路由（6+ 端点）；`auth.py` 新增 `get_current_user`
- **后端依赖**: 新增 twilio, alibabacloud-dysmsapi20170525, tencentcloud-sdk-python-sms, google-auth, pyjwt, cryptography
- **前端**: LoginModal 重构；新增 userStore, userAuth API；新增 2 个页面；router 增加用户路由守卫
- **配置**: .env 新增 SMS_PROVIDER 及各平台密钥、GOOGLE_CLIENT_ID、APPLE_SERVICE_ID 等
- **安全**: SMS 频率限制（60s/条, 10条/天）、验证码暴力破解保护、用户 JWT 7 天过期

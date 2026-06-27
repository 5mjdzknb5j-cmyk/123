## Context

饭师傅小饭桌是一个悉尼西区中式家常饭订阅平台，前端 Vue 3 + Element Plus + Pinia，后端 FastAPI + SQLAlchemy 2.0 (async) + MySQL。

当前状态：
- `LoginModal.vue` 有 4 个按钮（Apple / Google / 微信 / 手机号），全部无逻辑
- 后端只有管理员认证（Admin 表 + bcrypt 密码 + JWT），无用户认证
- User 表在下单时自动创建，仅存储 phone / name / address 等配送信息
- Order 表通过 `phone` 字段与 User 关联，无外键约束
- 已有 `python-jose` 做 JWT、`passlib` 做密码哈希

约束：
- Python 3.9（不能用 `X | None` 语法）
- 无 Redis，验证码存 MySQL
- 无 Alembic，数据库迁移用手写 SQL
- 澳洲用户为主，但需兼顾国内手机号（阿里云/腾讯云短信）

## Goals / Non-Goals

**Goals:**
- Phase 1: 手机号 SMS 验证码登录（MVP），含多平台 SMS 抽象层
- Phase 2: Google Sign-In OAuth 登录
- Phase 3: Apple Sign In OAuth 登录
- 用户 JWT 与管理员 JWT 共存互不干扰
- 前端登录态管理、路由守卫、用户资料/订单页面

**Non-Goals:**
- 微信登录（已确认不做）
- 密码登录（纯 SMS + OAuth）
- 邮箱验证码登录
- 管理员认证流程改造
- Stripe 支付集成（后续独立变更）
- 用户间社交功能

## Decisions

### D1: 验证码存储用 MySQL 而非 Redis

**选择**: MySQL `sms_codes` 表
**备选**: Redis TTL key
**理由**: 项目当前无 Redis 基础设施。SMS 验证码请求量低（非高并发场景），MySQL 完全满足。通过 `expires_at` 字段和惰性清理实现过期机制。未来如引入 Redis 可迁移。

### D2: 用户 JWT 与管理员 JWT 共用密钥，通过 type 字段区分

**选择**: 同一 `JWT_SECRET`，payload 加 `"type": "user"` 或 `"type": "admin"`
**备选**: 两套独立密钥
**理由**: 项目规模小，一个密钥足够。`get_current_user` 和 `get_current_admin` 各自校验 type 字段，互不干扰。管理员 token 保留现有 `role` + `username` 字段不变，用户 token 用 `type: "user"` 标识。

### D3: SMS 配置存数据库，通过管理后台切换

**选择**: `sms_config` 表存储平台类型 + 加密密钥 + 签名/模板，管理后台 UI 切换和配置；`backend/app/sms/` 包采用策略模式（SmsProvider 基类 + 4 个实现）
**备选 A**: 纯 .env 环境变量切换（需改 .env + 重启服务）
**备选 B**: SiteContent 表复用 key-value（密钥明文存储不安全，结构不清晰）
**理由**: 管理员可在后台随时切换 SMS 平台、更新密钥、发送测试短信，无需修改 .env 或重启服务。密钥用 Fernet 对称加密存储（以 JWT_SECRET 派生密钥），比明文安全。独立 `sms_config` 表结构清晰，每个平台一行。`.env` 中的 `SMS_PROVIDER` 作为 bootstrap 默认值，数据库配置优先级更高。

### D4: OAuth 用户绑定策略

**选择**: Google/Apple 登录优先按 `google_sub` / `apple_sub` 匹配已有 User，其次按 `email` 尝试绑定，最后新建
**备选**: 强制要求先绑定手机号
**理由**: 降低注册摩擦。用户可后续在"我的资料"页绑定手机号。如果 OAuth 返回的 email 与已有 User 的 email 匹配，自动关联。

### D5: 用户 Token 有效期 7 天

**选择**: 7 天，无 refresh token
**备选**: 24 小时 + refresh token
**理由**: 用户端操作频率低（每周看菜单/订餐），7 天过期减少重复登录。项目规模不需要 refresh token 复杂度。后续如需要可加。

### D6: 前端用户态与管理员态完全分离

**选择**: 新建 `userStore`（user_token），与现有 `authStore`（admin_token）独立
**备选**: 合并为一个 store
**理由**: 用户和管理员是不同角色、不同 UI、不同路由。分离后互不干扰，管理员在 `/admin` 路径下使用 admin_token，用户在主站使用 user_token。

## Risks / Trade-offs

- **[SMS 轰炸]** → 后端做频率限制：同号码 60s 内不重发，单日 10 条上限。查 sms_codes 表实现。
- **[验证码暴力破解]** → 同号码连续错误 5 次锁定 15 分钟。锁定信息存 sms_codes 表（通过 attempts 计数或独立字段）。
- **[MySQL 验证码表膨胀]** → 定期清理 expires_at 过期记录。可在每次 send 时顺带删除该号码的过期记录（惰性清理）。
- **[OAuth 平台依赖]** → Google/Apple 公钥端点不可用时登录失败。设置合理超时（5s），返回友好错误提示。
- **[手机号格式多样]** → 澳洲 `04xx` / `+614xx`，国内 `1xxxxxxxxxx` / `+861xxxxxxxxxx`。后端统一校验和存储为 E.164 格式（`+614xxxxxxxx`）。
- **[Python 3.9 兼容]** → 所有新代码使用 `Optional[X]` 而非 `X | None`。

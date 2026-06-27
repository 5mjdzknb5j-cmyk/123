# 饭师傅 · 小饭桌

悉尼西区中式家常饭订阅平台。前后端分离架构：Vue 3 + FastAPI + MySQL。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Pinia |
| 后端 | FastAPI + SQLAlchemy 2.0 (async) + aiomysql |
| 数据库 | MySQL 8.4 |
| 部署 | Docker Compose + Nginx 反代 |
| 认证 | JWT (python-jose) + bcrypt |

## 项目结构

```
webapp/
├── frontend/           # Vue 3 SPA
│   ├── src/
│   │   ├── api/        # Axios 封装
│   │   ├── components/ # 前台 UI 组件
│   │   ├── composables/# Vue Composition 工具
│   │   ├── router/     # Vue Router 配置
│   │   ├── stores/     # Pinia 状态管理
│   │   ├── styles/     # CSS 设计 token
│   │   └── views/      # 页面（前台 + admin/）
│   ├── Dockerfile
│   └── nginx.conf
├── backend/            # FastAPI 后端
│   ├── app/
│   │   ├── models/     # SQLAlchemy ORM 模型
│   │   ├── routers/    # API 路由 (public + admin)
│   │   ├── schemas/    # Pydantic 模型
│   │   ├── auth.py     # JWT + bcrypt
│   │   ├── config.py   # 环境变量
│   │   ├── database.py # async 数据库连接
│   │   └── main.py     # FastAPI 入口
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
├── deploy.sh
└── .env.example
```

## 本地开发

### 后端
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
# 配置 .env
uvicorn app.main:app --reload --port 8000
```

### 前端
```bash
cd frontend
npm install
npm run dev
```

前端开发时需配置 `VITE_API_BASE=http://localhost:8000` 指向后端。

## 生产部署

```bash
cp .env.example .env
# 编辑 .env 填入数据库密码和 JWT 密钥
./deploy.sh update
```

Docker Compose 会启动：
- **frontend** (Nginx): 端口 3000，静态资源 + `/api` 反代
- **backend** (Uvicorn): 端口 8000

1Panel 反代到 `http://127.0.0.1:3000`。

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| DB_HOST | MySQL 主机 | 127.0.0.1 |
| DB_PORT | MySQL 端口 | 3306 |
| DB_USER | 数据库用户名 | webapp_shop |
| DB_PASSWORD | 数据库密码 | (必填) |
| DB_NAME | 数据库名 | webapp_shop |
| JWT_SECRET | JWT 签名密钥 | (必填) |
| CORS_ORIGIN | CORS 允许源 | * |
| AUTH_METHODS | 前端启用的登录方式，逗号分隔 | email |
| AUTH_REQUIRE_LOGIN_TO_ORDER | 下单前是否强制登录 | true |
| STRIPE_SECRET_KEY | Stripe 密钥 | (选填) |
| STRIPE_PUBLISHABLE_KEY | Stripe 前端公钥 | (选填) |
| STRIPE_WEBHOOK_SECRET | Stripe Webhook 签名密钥 | (选填) |
| GOOGLE_PLACES_API_KEY | Google Places 地址搜索 | (选填) |
| ADMIN_NOTIFY_EMAIL | 订单通知邮箱 | (选填) |
| ADMIN_NOTIFY_EMAIL_PASSWORD | 通知邮箱密码/应用密码 | (选填) |

## 登录方式配置

通过 `AUTH_METHODS` 环境变量控制前端可用的登录方式，多个方式用逗号分隔。

| 值 | 说明 | 备注 |
|------|------|------|
| `email` | 邮箱验证码登录 | 默认且推荐，无需第三方依赖 |
| `sms` | 手机短信验证码 | 需配置 SMS_PROVIDER |
| `google` | Google Sign-In | 需配置 GOOGLE_CLIENT_ID |
| `apple` | Apple Sign In | 需配置 APPLE_SERVICE_ID |

示例：

```bash
# 仅邮箱（当前默认）
AUTH_METHODS=email

# 邮箱 + 短信
AUTH_METHODS=email,sms

# 全部开放
AUTH_METHODS=email,sms,google,apple
```

前端 `LoginModal` 会自动从 `GET /api/auth/config` 获取配置：
- 只有一种方式时，跳过选择页直接进入对应表单
- 多种方式时，展示选择列表

`AUTH_REQUIRE_LOGIN_TO_ORDER=true` 时，用户点击"预约"会先弹出登录框，登录成功后自动进入下单流程。

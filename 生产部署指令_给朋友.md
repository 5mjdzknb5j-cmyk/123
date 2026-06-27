# 饭师傅生产部署指令（给朋友）

这个项目是 Vue3 + Vite 前端、FastAPI 后端。当前代码已经加了生产启动保护、后台登录限流、公共接口限流、Stripe 金额校验、上传鉴权、订单/优惠券防篡改和数据库备份脚本。

你主要负责：

- 域名解析和 HTTPS
- 生产 `.env` 配置
- Stripe live key 和 webhook 配置
- 生产数据库和备份
- 最终部署与上线检查

## 1. 域名解析

在域名商后台添加：

```text
A    @      服务器公网 IP
A    www    服务器公网 IP
```

等待 DNS 生效后再继续。可以用：

```bash
dig 你的域名.com
dig www.你的域名.com
```

## 2. 生产 `.env`

在项目根目录创建 `.env`，不要提交到 git。

注意：下面变量名必须按当前代码写，不能改成别的名字。

```env
# 运行环境
ENV=production
PORT=8000

# 数据库
# 如果 MySQL 在宿主机，Docker 部署可用 host.docker.internal
# 如果 MySQL 是独立云数据库，DB_HOST 填云数据库地址
DB_HOST=host.docker.internal
DB_PORT=3306
DB_USER=webapp_shop
DB_PASSWORD=请填写强密码
DB_NAME=webapp_shop

# 也可以不用上面的 DB_*，直接填 DATABASE_URL
# 当前后端使用 aiomysql，格式如下：
# DATABASE_URL=mysql+aiomysql://webapp_shop:密码@host.docker.internal:3306/webapp_shop?charset=utf8mb4

# JWT 和后台初始化密码
JWT_SECRET=请填写32位以上随机字符串
ADMIN_INIT_PASSWORD=请填写后台初始化强密码
ADMIN_TOKEN_HOURS=12

# 只读后台账号：给朋友/财务/协助人员查看后台数据用，不能修改数据
VIEWER_INIT_USERNAME=viewer
VIEWER_INIT_PASSWORD=请填写给朋友看的只读后台强密码

# 域名、安全和 CORS
PUBLIC_SITE_URL=https://你的域名.com
CORS_ORIGIN=https://你的域名.com
CORS_ORIGINS=https://你的域名.com,https://www.你的域名.com
TRUSTED_HOSTS=你的域名.com,www.你的域名.com,localhost,127.0.0.1

# 登录方式
AUTH_METHODS=email
AUTH_REQUIRE_LOGIN_TO_ORDER=true
ALLOW_DEV_LOGIN=false

# Stripe：必须使用 live key
STRIPE_PUBLISHABLE_KEY=pk_live_xxxxxxxxxxxxxxxxxxxx
STRIPE_SECRET_KEY=sk_live_xxxxxxxxxxxxxxxxxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxxxxxx

# 后台新订单通知收件人，可先留空
ADMIN_NOTIFY_EMAIL=

# 前端构建变量
# 同域部署时留空即可，前端会请求当前域名下的 /api
VITE_API_BASE=
VITE_GOOGLE_PLACES_API_KEY=
```

说明：

- `ADMIN_INIT_PASSWORD` 是真正管理员账号的初始化密码，能修改订单、菜单、配送、退款等数据。
- `VIEWER_INIT_USERNAME` / `VIEWER_INIT_PASSWORD` 会创建一个只读后台账号。这个账号可以登录后台查看数据，但后端会禁止它执行保存、删除、退款、改订单、改菜单、改配送区域等写操作。
- 只读密码也必须用强密码，至少 12 位，不要用 `viewer123`、生日、手机号这类容易猜到的密码。

生成强密钥：

```bash
openssl rand -hex 32
openssl rand -base64 24
chmod 600 .env
```

重要说明：

- 生产环境不能使用默认后台密码 `fanshifu2026`。
- `ADMIN_INIT_PASSWORD` 只在第一次创建 `admin` 账号时生效；如果数据库里已经有 admin，改 `.env` 不会自动改旧密码。
- 当前代码没有读取 `RESEND_API_KEY`。邮件验证码和通知要在后台 `短信配置` 页面里配置 `邮箱 (SMTP)`，然后启用。
- 如果要开短信登录，不能用 `dry_run`，必须在后台配置真实短信平台，并把 `AUTH_METHODS` 改成包含 `sms`。

## 3. MySQL 初始化

创建数据库和账号，字符集使用 `utf8mb4`：

```sql
CREATE DATABASE webapp_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'webapp_shop'@'%' IDENTIFIED BY '请替换为强密码';
GRANT ALL PRIVILEGES ON webapp_shop.* TO 'webapp_shop'@'%';
FLUSH PRIVILEGES;
```

导入数据库结构：

```bash
mysql -h 127.0.0.1 -u webapp_shop -p webapp_shop < backend/migrations/deploy_full.sql
```

如果数据库不是本机，把 `-h` 改成实际地址。

## 4. Stripe live 配置

Stripe Dashboard 里切到 Live mode：

1. 复制 `pk_live_...` 到 `STRIPE_PUBLISHABLE_KEY`
2. 复制 `sk_live_...` 到 `STRIPE_SECRET_KEY`
3. 添加 webhook endpoint：

```text
https://你的域名.com/api/payment/webhook
```

建议至少订阅：

```text
checkout.session.completed
payment_intent.succeeded
```

4. 复制 webhook signing secret `whsec_...` 到 `STRIPE_WEBHOOK_SECRET`

支付回调成功后，后端会校验：

- Stripe metadata 里的订单号
- 支付金额
- 货币 AUD
- 订单状态

不要只靠前端跳转判断付款成功。

## 5. 邮件验证码 / 通知配置

部署完成并登录后台后：

1. 打开 `https://你的域名.com/admin/sms-config`
2. 选择 `邮箱 (SMTP)`
3. 填 SMTP 服务器、端口、账号、密码、发件邮箱
4. 保存并启用
5. 发送测试验证码

如果用 Resend、SendGrid、Mailgun 等服务，也按它们提供的 SMTP 信息填入，不是填 API key。

## 6. Docker 部署

首次部署：

```bash
chmod +x scripts/production-check.sh scripts/backup_mysql.sh deploy-production.sh
./scripts/production-check.sh
docker compose build --no-cache
docker compose up -d
docker compose ps
```

检查健康状态：

```bash
curl -i http://127.0.0.1:3008/api/health
```

应该返回：

```json
{"ok": true}
```

查看日志：

```bash
docker compose logs -f --tail=100 backend
docker compose logs -f --tail=100 frontend
```

也可以用项目自带脚本：

```bash
chmod +x deploy.sh deploy-production.sh
./deploy.sh status
./deploy.sh update
```

更推荐生产使用增强版脚本：

```bash
./deploy-production.sh
```

这个脚本会按顺序做：

- 生产 `.env` 自检
- 数据库备份
- 拉代码
- Docker Compose 配置检查
- 构建和启动
- 健康检查
- 失败时打印日志

如果只是临时本地测试、不想拉代码：

```bash
SKIP_GIT_PULL=true ./deploy-production.sh
```

## 7. Caddy HTTPS

当前 Docker Compose 暴露的是前端 Nginx：`3008:80`。

Caddy 应该反代到 `127.0.0.1:3008`，不是直接反代后端。

```caddyfile
你的域名.com {
    encode zstd gzip
    reverse_proxy 127.0.0.1:3008
}

www.你的域名.com {
    redir https://你的域名.com{uri} permanent
}
```

重载：

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

## 8. 防火墙

只开放 HTTP/HTTPS 和 SSH：

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

不要把 MySQL 端口直接暴露到公网。

## 9. 数据库备份

项目已包含备份脚本：

```bash
chmod +x scripts/backup_mysql.sh
./scripts/backup_mysql.sh
```

加每日 03:00 自动备份：

```bash
(crontab -l 2>/dev/null; echo "0 3 * * * cd $(pwd) && ./scripts/backup_mysql.sh >> logs/backup.log 2>&1") | crontab -
crontab -l
```

默认保留 30 天。备份文件在 `backups/`，不要提交到 git。

## 10. systemd 托管

推荐让 systemd 管理整个 Docker Compose 栈，服务器重启后会自动恢复：

```bash
sudo cp deploy/systemd/fanshifu.service /etc/systemd/system/fanshifu.service
sudo systemctl daemon-reload
sudo systemctl enable fanshifu
sudo systemctl start fanshifu
sudo systemctl status fanshifu
```

注意：`deploy/systemd/fanshifu.service` 默认项目目录是 `/opt/fanshifu`。如果项目实际放在别的位置，需要先改 service 文件里的路径。

如果不用 Docker，只单独跑 FastAPI 后端，可以参考：

```bash
deploy/systemd/fanshifu-backend.service
```

但当前项目更推荐 Docker Compose，因为前端 Nginx、后端、上传目录、健康检查都已经放在 compose 里。

## 11. 上线前最终检查

请逐项确认：

- [ ] 域名 `你的域名.com` 和 `www.你的域名.com` 都解析到服务器
- [ ] HTTPS 正常，浏览器没有证书错误
- [ ] `curl https://你的域名.com/api/health` 返回 `{"ok":true}`
- [ ] `.env` 里 `ENV=production`
- [ ] `.env` 里 `ALLOW_DEV_LOGIN=false`
- [ ] 后台密码不是默认密码
- [ ] 只读后台账号已配置，并验证能登录查看、不能保存/删除/退款/改订单
- [ ] `PUBLIC_SITE_URL` 是正式 HTTPS 域名
- [ ] `CORS_ORIGINS` 只包含正式域名
- [ ] `TRUSTED_HOSTS` 包含正式域名和 www 域名
- [ ] Stripe 使用 `pk_live_`、`sk_live_`、`whsec_`
- [ ] Stripe webhook endpoint 是 `https://你的域名.com/api/payment/webhook`
- [ ] 邮件 SMTP 在后台配置并测试成功
- [ ] 下单、支付、支付成功页、后台订单状态都测试通过
- [ ] `./scripts/production-check.sh` 通过
- [ ] 备份脚本手动执行成功
- [ ] `docker compose logs backend` 没有生产配置报错
- [ ] MySQL 没有暴露公网

如果任一项失败，不要正式推广下单链接，先把错误日志发回来。

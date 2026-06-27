## ADDED Requirements

### Requirement: 多容器 Docker Compose
系统 SHALL 使用 Docker Compose 编排 Nginx 和 FastAPI 两个容器，通过 1panel-network 连接现有 MySQL。

#### Scenario: docker compose up 启动成功
- **WHEN** 执行 `docker compose up -d`
- **THEN** nginx 和 backend 容器均正常运行，前端可访问，API 可调用

### Requirement: Nginx 反向代理
Nginx 容器 SHALL 托管前端静态文件并反代 API 请求。

#### Scenario: 前端路由
- **WHEN** 请求 `/` 或 `/admin` 或任意前端路由
- **THEN** 返回 Vue SPA 的 `index.html`（try_files）

#### Scenario: API 代理
- **WHEN** 请求 `/api/*`
- **THEN** 代理到 backend 容器的 8000 端口

#### Scenario: 静态资源缓存
- **WHEN** 请求 `/assets/*`（Vite 构建产物）
- **THEN** 返回长期缓存头 `max-age=31536000`

### Requirement: FastAPI 容器
FastAPI 容器 SHALL 运行 uvicorn，连接现有 MySQL，读取 .env 配置。

#### Scenario: 环境变量配置
- **WHEN** 容器启动
- **THEN** 从 .env 文件读取 DB_HOST、DB_PORT、DB_USER、DB_PASSWORD、DB_NAME、JWT_SECRET

### Requirement: 部署脚本
deploy.sh SHALL 更新为支持新架构的部署流程。

#### Scenario: 一键更新
- **WHEN** 执行 `./deploy.sh update`
- **THEN** 拉取代码、构建前端、构建后端镜像、重启容器

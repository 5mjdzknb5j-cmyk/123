#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
HEALTH_URL="${HEALTH_URL:-http://127.0.0.1:3008/api/health}"
SKIP_GIT_PULL="${SKIP_GIT_PULL:-false}"
SKIP_BACKUP="${SKIP_BACKUP:-false}"

log() {
  printf '\n\033[1;36m=== %s ===\033[0m\n' "$1"
}

die() {
  printf '\n\033[1;31m部署失败：%s\033[0m\n' "$1" >&2
  exit 1
}

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "缺少命令 $1"
}

health_check() {
  log "Health check"
  for i in $(seq 1 30); do
    if curl -fsS "$HEALTH_URL" >/dev/null 2>&1; then
      echo "健康检查通过: $HEALTH_URL"
      return 0
    fi
    echo "等待服务启动... ($i/30)"
    sleep 2
  done
  docker compose -f "$COMPOSE_FILE" logs --tail=120 backend frontend || true
  die "健康检查失败"
}

rollback_hint() {
  cat <<'EOF'

如果这次部署失败，可以先执行：
  docker compose logs --tail=120 backend frontend
  docker compose ps

如果是新镜像问题，可以回到上一版代码后重新执行：
  git checkout <上一版commit>
  ./deploy-production.sh
EOF
}

trap rollback_hint ERR

need_cmd docker
need_cmd curl

log "Preflight"
chmod +x scripts/production-check.sh scripts/backup_mysql.sh
./scripts/production-check.sh || die "生产自检未通过"

if [ "$SKIP_BACKUP" != "true" ]; then
  log "Database backup"
  ./scripts/backup_mysql.sh || die "数据库备份失败"
else
  echo "跳过数据库备份：SKIP_BACKUP=true"
fi

if [ "$SKIP_GIT_PULL" != "true" ] && [ -d .git ]; then
  log "Git pull"
  git pull --ff-only || die "git pull 失败"
else
  echo "跳过 git pull"
fi

log "Docker compose validation"
docker compose -f "$COMPOSE_FILE" config --quiet || die "docker compose 配置错误"

log "Build"
docker compose -f "$COMPOSE_FILE" build --pull || die "Docker build 失败"

log "Start"
docker compose -f "$COMPOSE_FILE" up -d --remove-orphans || die "容器启动失败"

health_check

log "Post-deploy status"
docker compose -f "$COMPOSE_FILE" ps

log "Cleanup"
docker image prune -f >/dev/null || true

log "Deploy complete"

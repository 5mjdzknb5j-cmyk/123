#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

ENV_FILE="${ENV_FILE:-.env}"
LOCAL_HEALTH_URL="${LOCAL_HEALTH_URL:-http://127.0.0.1:3008/api/health}"
PUBLIC_HEALTH_URL="${PUBLIC_HEALTH_URL:-}"

ok_count=0
warn_count=0
fail_count=0

ok() {
  ok_count=$((ok_count + 1))
  printf '✅ %s\n' "$1"
}

warn() {
  warn_count=$((warn_count + 1))
  printf '⚠️  %s\n' "$1"
}

fail() {
  fail_count=$((fail_count + 1))
  printf '❌ %s\n' "$1"
}

require_var() {
  local name="$1"
  local value="${!name:-}"
  if [ -z "$value" ]; then
    fail "$name 未配置"
  else
    ok "$name 已配置"
  fi
}

is_placeholder() {
  local value="$1"
  case "$value" in
    ""|*your*|*YOUR*|*example*|*CHANGE*|*change-this*|*这里*|*请填写*|*你的域名*)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

load_env() {
  if [ ! -f "$ENV_FILE" ]; then
    fail "找不到 $ENV_FILE"
    return
  fi
  set -a
  # shellcheck disable=SC1090
  . "$ENV_FILE"
  set +a
  ok "已读取 $ENV_FILE"
}

check_env() {
  require_var ENV
  [ "${ENV:-}" = "production" ] && ok "ENV=production" || fail "ENV 必须是 production"

  require_var JWT_SECRET
  local_jwt="${JWT_SECRET:-}"
  if [ "${#local_jwt}" -ge 32 ] && [ "$local_jwt" != "dev-secret-change-me" ] && ! is_placeholder "$local_jwt"; then
    ok "JWT_SECRET 长度合格"
  else
    fail "JWT_SECRET 太短、仍是默认值或仍是占位符"
  fi

  require_var ADMIN_INIT_PASSWORD
  local_admin_password="${ADMIN_INIT_PASSWORD:-}"
  if [ "$local_admin_password" != "fanshifu2026" ] && [ "${#local_admin_password}" -ge 12 ] && ! is_placeholder "$local_admin_password"; then
    ok "ADMIN_INIT_PASSWORD 不是默认弱密码"
  else
    fail "ADMIN_INIT_PASSWORD 不能使用默认值/占位符，且至少 12 位"
  fi

  if [ -n "${VIEWER_INIT_USERNAME:-}" ] || [ -n "${VIEWER_INIT_PASSWORD:-}" ]; then
    require_var VIEWER_INIT_USERNAME
    require_var VIEWER_INIT_PASSWORD
    local_viewer_password="${VIEWER_INIT_PASSWORD:-}"
    if [ "${#local_viewer_password}" -ge 12 ] && ! is_placeholder "$local_viewer_password"; then
      ok "VIEWER_INIT_PASSWORD 长度合格"
    else
      fail "VIEWER_INIT_PASSWORD 不能使用占位符，且至少 12 位"
    fi
  else
    warn "未配置只读后台账号 VIEWER_INIT_USERNAME / VIEWER_INIT_PASSWORD"
  fi

  [ "${ALLOW_DEV_LOGIN:-}" = "false" ] && ok "ALLOW_DEV_LOGIN=false" || fail "生产必须关闭 ALLOW_DEV_LOGIN"

  require_var PUBLIC_SITE_URL
  case "${PUBLIC_SITE_URL:-}" in
    https://*) ! is_placeholder "${PUBLIC_SITE_URL:-}" && ok "PUBLIC_SITE_URL 使用 HTTPS" || fail "PUBLIC_SITE_URL 仍是占位符" ;;
    *) fail "PUBLIC_SITE_URL 必须以 https:// 开头" ;;
  esac

  require_var CORS_ORIGINS
  case ",${CORS_ORIGINS:-}," in
    *,\*,*) fail "CORS_ORIGINS 不能包含 *" ;;
    *) ! is_placeholder "${CORS_ORIGINS:-}" && ok "CORS_ORIGINS 未使用通配符" || fail "CORS_ORIGINS 仍是占位符" ;;
  esac

  require_var TRUSTED_HOSTS
  if is_placeholder "${TRUSTED_HOSTS:-}"; then
    fail "TRUSTED_HOSTS 仍是占位符"
  fi

  if [ -z "${DATABASE_URL:-}" ]; then
    require_var DB_HOST
    require_var DB_USER
    require_var DB_PASSWORD
    require_var DB_NAME
    if is_placeholder "${DB_PASSWORD:-}"; then
      fail "DB_PASSWORD 仍是占位符"
    fi
  else
    case "$DATABASE_URL" in
      mysql+aiomysql://*) ok "DATABASE_URL 使用 mysql+aiomysql" ;;
      *) fail "DATABASE_URL 应使用 mysql+aiomysql:// 格式" ;;
    esac
  fi

  if [ -n "${STRIPE_PUBLISHABLE_KEY:-}" ] || [ -n "${STRIPE_SECRET_KEY:-}" ]; then
    case "${STRIPE_PUBLISHABLE_KEY:-}" in
      pk_live_*) ok "Stripe publishable key 是 live 模式" ;;
      *) fail "STRIPE_PUBLISHABLE_KEY 必须是 pk_live_ 开头" ;;
    esac
    case "${STRIPE_SECRET_KEY:-}" in
      sk_live_*) ok "Stripe secret key 是 live 模式" ;;
      *) fail "STRIPE_SECRET_KEY 必须是 sk_live_ 开头" ;;
    esac
    case "${STRIPE_WEBHOOK_SECRET:-}" in
      whsec_*) ok "Stripe webhook secret 已配置" ;;
      *) fail "STRIPE_WEBHOOK_SECRET 必须配置 whsec_ 开头的签名密钥" ;;
    esac
  else
    warn "Stripe key 未配置，线上 Stripe 支付不会启用"
  fi

  if [ "${AUTH_METHODS:-}" != "${AUTH_METHODS/dry_run/}" ]; then
    fail "AUTH_METHODS 不应包含 dry_run"
  fi
  if [[ ",${AUTH_METHODS:-}," == *",sms,"* ]] && [ "${SMS_PROVIDER:-dry_run}" = "dry_run" ]; then
    fail "生产短信登录不能使用 SMS_PROVIDER=dry_run"
  fi
}

check_files() {
  [ -f docker-compose.yml ] && ok "docker-compose.yml 存在" || fail "缺少 docker-compose.yml"
  [ -f frontend/nginx.conf ] && ok "frontend/nginx.conf 存在" || fail "缺少 frontend/nginx.conf"
  [ -x scripts/backup_mysql.sh ] && ok "备份脚本可执行" || warn "scripts/backup_mysql.sh 不可执行，可运行 chmod +x scripts/backup_mysql.sh"
}

check_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    warn "当前机器没有 docker 命令，跳过 Docker 检查"
    return
  fi
  if docker compose config --quiet; then
    ok "docker compose config 通过"
  else
    fail "docker compose config 失败"
  fi
}

check_health() {
  if command -v curl >/dev/null 2>&1; then
    if curl -fsS "$LOCAL_HEALTH_URL" >/dev/null 2>&1; then
      ok "本机健康检查通过: $LOCAL_HEALTH_URL"
    else
      warn "本机健康检查未通过: $LOCAL_HEALTH_URL"
    fi
    if [ -n "$PUBLIC_HEALTH_URL" ]; then
      if curl -fsS "$PUBLIC_HEALTH_URL" >/dev/null 2>&1; then
        ok "公网健康检查通过: $PUBLIC_HEALTH_URL"
      else
        fail "公网健康检查失败: $PUBLIC_HEALTH_URL"
      fi
    fi
  else
    warn "没有 curl，跳过健康检查"
  fi
}

load_env
check_env
check_files
check_docker
check_health

printf '\n自检结果：%s 通过，%s 警告，%s 失败\n' "$ok_count" "$warn_count" "$fail_count"

if [ "$fail_count" -gt 0 ]; then
  exit 1
fi

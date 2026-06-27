#!/bin/bash
set -e

APP_NAME="fanshifu"
COMPOSE_FILE="docker-compose.yml"
BACKEND_CONTAINER="fanshifu-backend"
HEALTH_URL="http://localhost:3008/api/health"

log() { echo -e "\033[1;36m=== $1 ===\033[0m"; }

health_check() {
  log "Health check"
  for i in $(seq 1 15); do
    code=$(curl -s -o /dev/null -w "%{http_code}" "$HEALTH_URL" 2>/dev/null || echo "000")
    if [ "$code" = "200" ]; then
      echo "  ✓ Backend healthy (attempt $i)"
      return 0
    fi
    echo "  · Waiting... ($i/15, got $code)"
    sleep 2
  done
  echo "  ✗ Health check failed after 30s"
  docker compose -f "$COMPOSE_FILE" logs --tail=30 backend
  return 1
}

dns_check() {
  log "DNS isolation check"
  local count
  count=$(docker network inspect 1panel-network \
    --format '{{range .Containers}}{{.Name}} {{end}}' 2>/dev/null \
    | tr ' ' '\n' | grep -c 'backend' || true)
  if [ "$count" -gt 1 ]; then
    echo "  ⚠ WARNING: $count containers with 'backend' in name on 1panel-network:"
    docker network inspect 1panel-network \
      --format '{{range .Containers}}{{.Name}} {{end}}' | tr ' ' '\n' | grep 'backend'
    echo "  → Other projects' backends may cause DNS round-robin. Consider disconnecting them."
  else
    echo "  ✓ Only 1 backend on shared network, no conflict"
  fi
}

case "${1:-update}" in
  update)
    log "Pulling latest code"
    git pull --ff-only

    log "Stopping old containers"
    docker compose -f "$COMPOSE_FILE" down --remove-orphans

    log "Building containers (no cache)"
    docker compose -f "$COMPOSE_FILE" build --no-cache

    log "Starting containers"
    docker compose -f "$COMPOSE_FILE" up -d

    health_check
    dns_check

    log "Cleaning dangling images"
    docker image prune -f

    log "Deploy complete"
    docker compose -f "$COMPOSE_FILE" ps
    ;;
  stop)
    docker compose -f "$COMPOSE_FILE" down --remove-orphans
    log "Stopped"
    ;;
  logs)
    docker compose -f "$COMPOSE_FILE" logs -f --tail=100
    ;;
  restart)
    docker compose -f "$COMPOSE_FILE" down --remove-orphans
    docker compose -f "$COMPOSE_FILE" up -d
    health_check
    log "Restarted"
    ;;
  status)
    docker compose -f "$COMPOSE_FILE" ps
    dns_check
    echo ""
    log "Quick API test"
    for ep in /api/health /api/plans /api/cycles /api/menus; do
      code=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:3008${ep}" 2>/dev/null || echo "000")
      if [ "$code" = "200" ]; then echo "  ✓ $ep => $code"
      else echo "  ✗ $ep => $code"; fi
    done
    ;;
  *)
    echo "Usage: ./deploy.sh [update|stop|logs|restart|status]"
    ;;
esac

#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "=== Контейнеры ==="
docker compose ps

echo ""
echo "=== Потребление ресурсов (docker stats) ==="
docker stats --no-stream museum_web museum_db || true

echo ""
echo "=== Проверка /health ==="
curl -i -s http://localhost:8000/health || true

echo ""
echo "=== Последние логи (museum_web) ==="
docker compose logs --tail=20 web

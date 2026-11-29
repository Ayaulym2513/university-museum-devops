#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "Ошибка: файл .env не найден. Скопируйте .env.example в .env и задайте параметры."
  exit 1
fi

echo "[1/3] Сборка и запуск контейнеров..."
docker compose up -d --build

echo "[2/3] Ожидание готовности /health..."
for i in $(seq 1 20); do
  if curl -fsS http://localhost:8000/health >/dev/null 2>&1; then
    echo "Сервис доступен: $(curl -fsS http://localhost:8000/health)"
    break
  fi
  sleep 1
done

echo "[3/3] Текущий статус сервисов:"
docker compose ps

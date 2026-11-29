#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

DB_USER="${POSTGRES_USER:-museum_admin}"
DB_NAME="${POSTGRES_DB:-museum_db}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP_FILE="backups/museum_backup_${TIMESTAMP}.sql"

mkdir -p backups
docker exec -e PGPASSWORD="${POSTGRES_PASSWORD:-change_me_secure_password}" museum_db \
  pg_dump -U "$DB_USER" -d "$DB_NAME" --clean --if-exists > "$BACKUP_FILE"

echo "Резервная копия создана: $BACKUP_FILE"
echo ""
echo "Для восстановления из дампа выполните:"
echo "cat $BACKUP_FILE | docker exec -i -e PGPASSWORD=\"\${POSTGRES_PASSWORD:-change_me_secure_password}\" museum_db psql -U $DB_USER -d $DB_NAME"

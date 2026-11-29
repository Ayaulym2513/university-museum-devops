# Университет мұражайының экспонаттарын есепке алу жүйесі (Вариант 42)

Информационная система учета экспонатов музея университета в рамках СӨЖ №15 по дисциплине «DevOps қолданбалы аспектілері».

## Архитектура и ключевые решения
- **Backend:** FastAPI + SQLAlchemy + Pydantic (`app/main.py`, `app/models.py`, `app/database.py`).
- **БД:** PostgreSQL 16 в отдельном именованном томе `museum_pgdata` и изолированной сети `db_isolated_net` (`internal: true`), без прямого проброса порта наружу.
- **Безопасность:** запуск приложения под `non-root` пользователем `appuser`, переменные окружения в `.env` (исключен через `.gitignore`).
- **Автоматизация:** скрипты `scripts/deploy.sh`, `scripts/status.sh`, `scripts/backup.sh`.
- **CI/CD:** GitHub Actions (`.github/workflows/ci.yml`) — проверка стиля `flake8`, автотесты `pytest` и сборка Docker-образа.

## Быстрый запуск
```bash
./scripts/deploy.sh
./scripts/status.sh

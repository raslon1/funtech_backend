# Order Service (FastAPI + Kafka + Redis + Celery)

## Требования
- FastAPI, SQLAlchemy, Alembic, PostgreSQL
- Redis (кеш + Celery broker)
- Kafka (событие `new_order`)
- Dishka (DI), Pydantic-settings, JWT (OAuth2 Password Flow)
- Docker Compose для инфраструктуры

## Запуск через Docker
```bash
cp env.example .env
docker compose up --build
```
Сервисы:
- API: http://localhost:8000 (Swagger /docs)
- Postgres: localhost:5432
- Redis: localhost:6379
- Kafka: localhost:9092
- Celery worker: сервис `worker`
- Kafka consumer → Celery: сервис `consumer`

## Локальный запуск (без Docker)
```bash
python -m venv .venv
source .venv/bin/activate
cp env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Миграции
```bash
alembic upgrade head
```

## Бизнес-поток
1. POST `/register/` — регистрация пользователя.
2. POST `/token/` — получение JWT (OAuth2 password flow).
3. POST `/orders/` — создание заказа (только авторизованный пользователь), публикуется событие `new_order` в Kafka.
4. GET `/orders/{order_id}/` — получить заказ. Повторные запросы читают из Redis (TTL 5 минут).
5. PATCH `/orders/{order_id}/` — смена статуса заказа.
6. GET `/orders/user/{user_id}/` — все заказы пользователя.

Kafka consumer (`app/worker/consumer.py`) читает `new_order` и запускает Celery-задачу `process_order_task`, которая эмулирует обработку (sleep 2s и логирует).

## Конфигурация
Все переменные окружения в `env.example`. Чувствительные данные не закодированы и должны задаваться через окружение.

## Архитектура
- `app/domain` — сущности и интерфейсы репозиториев (DDD, Repo pattern).
- `app/infrastructure` — SQLAlchemy модели, репозитории, безопасность, кеш, Kafka, Celery.
- `app/api` — FastAPI роуты, зависимости, валидация схемами Pydantic.
- `app/worker` — Kafka consumer → Celery.
- DI: Dishka провайдеры в `app/di.py`.

## Rate limiting и безопасность
- Rate limiting через `slowapi` (значение `RATE_LIMIT` в env).
- OAuth2 Password Flow, bcrypt-хэширование, JWT.
- CORS ограничен на localhost домены (меняется в `app/main.py`).

## Тестирование (минимально)
Можно выполнить smoke-тесты после запуска API:
```bash
http POST :8000/register/ email=test@example.com password=secret123
http --form POST :8000/token/ username=test@example.com password=secret123
# Использовать токен:
http POST :8000/orders/ "Authorization: Bearer <token>" items:='[{"product_id": 1, "price":113.3, "qty":1}]' total_price:=10
```
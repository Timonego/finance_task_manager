# Monthly Finance Task Manager

REST API для планирования месячных финансовых целей, задач и контроля расходов.
Пользователь создаёт месячные планы, добавляет внутри них задачи (статьи расходов)
с бюджетом, фиксирует фактические траты и получает статистику отклонений.

Проект построен по чистой модульной архитектуре с разделением слоёв:
**API → Service → Repository → Models / Schemas**.

## Технологический стек

| Назначение      | Технология            |
|-----------------|-----------------------|
| Язык            | Python 3.10+          |
| Web-фреймворк   | FastAPI               |
| ASGI-сервер     | Uvicorn               |
| База данных     | SQLite                |
| ORM             | SQLAlchemy 2.0        |
| Валидация       | Pydantic v2           |
| Миграции        | Alembic               |
| Конфигурация    | pydantic-settings     |
| Тесты           | pytest                |
| Документация    | Swagger UI (`/docs`)  |

## Структура проекта

```
finance_task_manager/
├── app/
│   ├── main.py                 # точка входа, регистрация роутеров, обработчики ошибок
│   ├── core/
│   │   ├── config.py           # настройки (pydantic-settings)
│   │   ├── database.py         # engine, session, Base
│   │   ├── logging_middleware.py
│   │   └── seed.py             # автозаполнение демо-данными
│   ├── models/                 # ORM-модели: plan, task, expense, enums
│   ├── schemas/                # Pydantic-схемы: plan, task, expense, stats, common
│   ├── repositories/           # доступ к данным
│   ├── services/               # бизнес-логика (finance_service, stats_service)
│   ├── api/                    # роутеры: plans, tasks, expenses, stats
│   └── utils/calculations.py   # вычисления статуса и статистики
├── alembic/                    # миграции
├── tests/                      # pytest (18 тестов)
├── requirements.txt
└── README.md
```

## Бизнес-сущности

- **MonthlyPlan** — месячный план: `title, month, year, planned_budget, description`.
- **Task** — финансовая цель / статья расходов: `title, category, planned_amount,
  actual_amount, status`.
  - категории: `food, transport, entertainment, education, health, savings, utilities, other`
  - статусы: `planned, in_progress, completed, exceeded`
- **Expense** — конкретная транзакция: `amount, description, expense_date`.

### Автоматическая бизнес-логика

- При добавлении расхода `actual_amount` задачи пересчитывается.
- Статус задачи вычисляется автоматически:
  - `actual == 0` → `planned`
  - `0 < actual < planned` → `in_progress`
  - `actual == planned` → `completed`
  - `actual > planned` → `exceeded`
- Месячная статистика:
  - `remaining_budget = planned_budget - total_actual`
  - `completion_percentage = total_actual / planned_budget * 100`

### Валидация (HTTP 400 / 404 / 422)

- `planned_amount > 0`, `amount > 0`, `planned_budget > 0`
- `month` ∈ [1, 12], `year >= 2025`
- несуществующий план/задача → **404**, ошибка валидации тела → **422**.

## Установка

```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

```bash
# Linux / macOS
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Конфигурация — через переменные окружения или `.env` (см. `.env.example`).

## Запуск

```bash
uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

При старте таблицы создаются автоматически, а база заполняется демо-данными
(план «Финансовый план на июнь 2026» с задачами и расходами). Отключить seed:
`SEED_ON_STARTUP=false`.

## Миграции (Alembic)

```bash
# применить миграции
alembic upgrade head

# сгенерировать новую миграцию по изменениям моделей
alembic revision --autogenerate -m "описание"

# откатить на одну версию назад
alembic downgrade -1
```

## Тесты

```bash
pytest
```

## REST API

### Monthly Plans
| Метод  | Путь              | Описание            |
|--------|-------------------|---------------------|
| POST   | `/plans`          | создать план        |
| GET    | `/plans`          | список планов        |
| GET    | `/plans/{id}`     | план по id          |
| PUT    | `/plans/{id}`     | обновить план        |
| DELETE | `/plans/{id}`     | удалить план        |

### Tasks
| Метод  | Путь                       | Описание                       |
|--------|----------------------------|--------------------------------|
| POST   | `/plans/{plan_id}/tasks`   | добавить задачу                |
| GET    | `/plans/{plan_id}/tasks`   | задачи плана (фильтр + paging) |
| PATCH  | `/tasks/{task_id}`         | обновить задачу                |
| DELETE | `/tasks/{task_id}`         | удалить задачу                 |

### Expenses
| Метод  | Путь                         | Описание           |
|--------|------------------------------|--------------------|
| POST   | `/tasks/{task_id}/expenses`  | добавить расход    |
| GET    | `/tasks/{task_id}/expenses`  | расходы задачи     |

### Statistics
| Метод | Путь                          | Описание                  |
|-------|-------------------------------|---------------------------|
| GET   | `/stats/month/{plan_id}`      | сводка по месяцу          |
| GET   | `/stats/categories/{plan_id}` | разбивка по категориям    |

### Пагинация и фильтрация

Списки поддерживают `?limit=&offset=` и возвращают объект
`{ "items": [...], "total": N, "limit": L, "offset": O }`.
Задачи дополнительно фильтруются: `?category=food&status=in_progress`.

## Примеры запросов (curl)

```bash
# Создать план
curl -X POST http://127.0.0.1:8000/plans \
  -H "Content-Type: application/json" \
  -d '{"title":"План на июль 2026","month":7,"year":2026,"planned_budget":50000,"description":"Лето"}'

# Список планов
curl "http://127.0.0.1:8000/plans?limit=10&offset=0"

# Добавить задачу в план 1
curl -X POST http://127.0.0.1:8000/plans/1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Продукты","category":"food","planned_amount":15000}'

# Задачи плана с фильтром по статусу
curl "http://127.0.0.1:8000/plans/1/tasks?status=in_progress"

# Зафиксировать расход по задаче 1
curl -X POST http://127.0.0.1:8000/tasks/1/expenses \
  -H "Content-Type: application/json" \
  -d '{"amount":4500,"description":"Супермаркет","expense_date":"2026-07-05"}'

# Обновить задачу (частично)
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"planned_amount":18000}'

# Статистика по месяцу
curl http://127.0.0.1:8000/stats/month/1

# Статистика по категориям
curl http://127.0.0.1:8000/stats/categories/1
```

Пример ответа `GET /stats/month/1`:

```json
{
  "plan_id": 1,
  "total_planned": 50000.0,
  "total_actual": 33000.0,
  "remaining_budget": 27000.0,
  "overspent_amount": 0.0,
  "completion_percentage": 55.0
}
```

Пример ответа `GET /stats/categories/1`:

```json
{
  "plan_id": 1,
  "categories": {
    "food": { "planned": 15000.0, "actual": 8500.0 },
    "transport": { "planned": 5000.0, "actual": 5000.0 }
  }
}
```

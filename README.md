# REST Queue - Асинхронная система обработки задач

Система для создания и асинхронной обработки задач через REST API с использованием очереди сообщений RabbitMQ.

## 📋 Описание проекта

REST Queue - это микросервисная система, которая позволяет:
- Создавать задачи через REST API
- Отправлять задачи в очередь RabbitMQ для асинхронной обработки
- Обрабатывать задачи в фоновом режиме с помощью воркеров
- Отслеживать статус задач (pending, processing, done, failed)

### Основной функционал

1. **REST API** - создание задач через HTTP запросы
2. **Очередь сообщений** - использование RabbitMQ для надежной доставки задач
3. **Фоновая обработка** - воркеры обрабатывают задачи асинхронно
4. **База данных** - хранение задач и их статусов в PostgreSQL

## 🏗️ Архитектура

Проект следует принципам **чистой архитектуры** и разделен на слои:

```
┌─────────────────────────────────────────────────────────┐
│                    REST API Layer                        │
│              (FastAPI endpoints)                         │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                 Application Layer                        │
│         (Business logic, CRUD operations)               │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼────────┐      ┌─────────▼──────────┐
│  Database      │      │   Queue Manager    │
│  (PostgreSQL)  │      │   (RabbitMQ)       │
└────────────────┘      └────────────────────┘
                                │
                        ┌────────▼──────────┐
                        │   Worker Process  │
                        │  (Task Processor) │
                        └───────────────────┘
```

### Компоненты системы

1. **API Service** (`main.py`, `src/api/`)
   - FastAPI приложение
   - REST endpoints для создания задач
   - Интеграция с RabbitMQ для публикации задач

2. **Worker Service** (`src/core/queue/worker.py`)
   - Потребитель очереди RabbitMQ
   - Обработка задач из очереди
   - Обновление статусов в базе данных

3. **Database Layer** (`src/core/database/`)
   - SQLAlchemy ORM с асинхронной поддержкой
   - Миграции через Alembic
   - CRUD операции

4. **Queue Layer** (`src/core/queue/`)
   - Менеджер подключений к RabbitMQ
   - Публикация и потребление сообщений

## 🛠️ Технологический стек

### Backend
- **Python 3.12+** - основной язык программирования
- **FastAPI** - современный веб-фреймворк для создания API
- **SQLAlchemy 2.0** - ORM для работы с базой данных
- **Alembic** - система миграций базы данных
- **Pydantic** - валидация данных и схемы
- **Pika** - клиент для RabbitMQ

### База данных
- **PostgreSQL 16** - реляционная база данных
- **asyncpg** - асинхронный драйвер для PostgreSQL
- **psycopg2** - синхронный драйвер для миграций

### Очередь сообщений
- **RabbitMQ 3** - брокер сообщений
- **Management UI** - веб-интерфейс для мониторинга

### Инфраструктура
- **Docker** - контейнеризация приложения
- **Docker Compose** - оркестрация сервисов
- **uv** - современный менеджер пакетов Python

## 📁 Структура проекта

```
rest_queue/
├── alembic.ini                 # Конфигурация Alembic
├── docker-compose.yml          # Docker Compose конфигурация
├── Dockerfile                  # Docker образ приложения
├── main.py                     # Точка входа FastAPI приложения
├── pyproject.toml              # Зависимости проекта
├── README.md                   # Документация
│
├── src/
│   ├── api/                    # API endpoints
│   │   └── v1/
│   │       └── task.py         # REST API для задач
│   │
│   ├── app/                    # Бизнес-логика приложения
│   │   └── tasks/
│   │       ├── crud.py         # CRUD операции для задач
│   │       ├── model.py        # SQLAlchemy модели
│   │       └── schema.py       # Pydantic схемы
│   │
│   └── core/                   # Ядро приложения
│       ├── alembic/            # Миграции базы данных
│       │   └── versions/       # Файлы миграций
│       ├── config/              # Конфигурация
│       │   ├── settings.py     # Настройки приложения
│       │   └── schema.py       # Базовые схемы
│       ├── database/            # Работа с БД
│       │   ├── crud.py          # Базовый CRUD класс
│       │   ├── init_db.py       # Инициализация БД
│       │   ├── model.py         # Базовые модели
│       │   └── session.py       # Сессии БД
│       └── queue/               # Работа с очередью
│           ├── init_queue.py    # Менеджер очереди
│           ├── proccess_task.py # Обработка задач
│           └── worker.py        # Воркер для обработки
```

## 🚀 Быстрый старт

### Требования

- **Docker** версии 20.10+
- **Docker Compose** версии 2.0+
- **Git** (опционально, для клонирования репозитория)

### Установка и запуск

1. **Клонируйте репозиторий** (если используете Git):
   ```bash
   git clone https://github.com/gigabait15/rest_queue.git
   cd rest_queue
   ```

2. **Создайте файл `.env`** в корне проекта:
   ```env
   # Database settings
   DB_NAME=rest_queue
   DB_USER=postgres
   DB_PASSWORD=postgres
   DB_HOST=postgres
   DB_PORT=5433

   # RabbitMQ settings
   RABBIT_HOST=rabbitmq
   RABBIT_PORT=5672
   RABBIT_USER=guest
   RABBIT_PASSWORD=guest
   RABBIT_VHOST=/
   ```

3. **Запустите проект через Docker Compose**:
   ```bash
   docker-compose up --build
   ```

   Или в фоновом режиме:
   ```bash
   docker-compose up -d --build
   ```

4. **Проверьте статус сервисов**:
   ```bash
   docker-compose ps
   ```

### Доступ к сервисам

После успешного запуска доступны следующие сервисы:

- **REST API**: http://localhost:8000
- **API Documentation (Swagger)**: http://localhost:8000/api/v1/docs
- **API Documentation (ReDoc)**: http://localhost:8000/api/v1/redoc
- **RabbitMQ Management UI**: http://localhost:15672
  - Логин: `guest`
  - Пароль: `guest`
- **PostgreSQL**: `localhost:5433`
  - База данных: `rest_queue`
  - Пользователь: `postgres`
  - Пароль: `postgres`

## 📖 Использование API

### Создание задачи

```bash
curl -X POST "http://localhost:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "payload": {
      "action": "process_data",
      "data": {"key": "value"}
    }
  }'
```

**Ответ:**
```json
{
  "data": {
    "id": 1,
    "payload": {
      "action": "process_data",
      "data": {"key": "value"}
    },
    "status": "pending",
    "result": null,
    "created_at": "2026-02-01T12:00:00",
    "updated_at": null,
    "deleted_at": null
  }
}
```

### Статусы задач

- `pending` - задача создана и ожидает обработки
- `processing` - задача обрабатывается воркером
- `done` - задача успешно выполнена
- `failed` - произошла ошибка при обработке

## 🔧 Управление сервисами

### Просмотр логов

```bash
# Все сервисы
docker-compose logs -f

# Конкретный сервис
docker-compose logs -f api
docker-compose logs -f worker
docker-compose logs -f postgres
docker-compose logs -f rabbitmq
```

### Остановка сервисов

```bash
docker-compose stop
```

### Перезапуск сервисов

```bash
docker-compose restart
```

### Остановка и удаление контейнеров

```bash
docker-compose down
```

### Остановка с удалением volumes (очистка данных)

```bash
docker-compose down -v
```

### Пересборка образов

```bash
docker-compose build --no-cache
docker-compose up -d
```

## 🗄️ Работа с базой данных

### Миграции

Миграции выполняются автоматически при запуске API сервиса. Для ручного управления:

```bash
# Войти в контейнер API
docker-compose exec api bash

# Создать новую миграцию
alembic revision --autogenerate -m "description"

# Применить миграции
alembic upgrade head

# Откатить последнюю миграцию
alembic downgrade -1
```

### Подключение к базе данных

```bash
# Через Docker
docker-compose exec postgres psql -U postgres -d rest_queue

# Или через внешний клиент
psql -h localhost -p 5433 -U postgres -d rest_queue
```

## 🔍 Мониторинг

### RabbitMQ Management UI

1. Откройте http://localhost:15672
2. Войдите с учетными данными `guest/guest`
3. Перейдите в раздел **Queues** для просмотра очереди `tasks`
4. В разделе **Connections** можно увидеть подключения воркеров

### Проверка здоровья сервисов

```bash
# Статус всех контейнеров
docker-compose ps

# Проверка API
curl http://localhost:8000/api/v1/docs

# Проверка RabbitMQ
curl http://localhost:15672/api/overview
```

## 🧪 Разработка

### Локальная разработка без Docker

1. **Установите зависимости**:
   ```bash
   # Установите uv (если еще не установлен)
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Установите зависимости проекта
   uv sync
   ```

2. **Настройте переменные окружения** в `.env`

3. **Запустите PostgreSQL и RabbitMQ** (через Docker или локально):
   ```bash
   docker-compose up -d postgres rabbitmq
   ```

4. **Примените миграции**:
   ```bash
   source .venv/bin/activate
   alembic upgrade head
   ```

5. **Запустите API**:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Запустите воркер** (в отдельном терминале):
   ```bash
   python src/core/queue/worker.py
   ```

### Структура кода

- **API Layer** (`src/api/`) - HTTP endpoints, валидация запросов
- **Application Layer** (`src/app/`) - бизнес-логика, CRUD операции
- **Core Layer** (`src/core/`) - инфраструктура: БД, очереди, конфигурация

## 🐛 Решение проблем

### Порт 5432 уже занят

Если порт PostgreSQL занят, измените `DB_PORT` в `.env` на другой порт (например, 5433).

### Ошибка подключения к RabbitMQ

Проверьте, что RabbitMQ контейнер запущен:
```bash
docker-compose ps rabbitmq
docker-compose logs rabbitmq
```

### Ошибка миграций

Убедитесь, что база данных создана и доступна:
```bash
docker-compose exec postgres psql -U postgres -c "\l"
```

### Воркер не обрабатывает задачи

1. Проверьте логи воркера:
   ```bash
   docker-compose logs worker
   ```

2. Убедитесь, что очередь создана в RabbitMQ Management UI

3. Проверьте подключение воркера к RabbitMQ

## 📝 Переменные окружения

| Переменная | Описание | Значение по умолчанию |
|-----------|-----------|---------------------|
| `DB_NAME` | Имя базы данных | `rest_queue` |
| `DB_USER` | Пользователь БД | `postgres` |
| `DB_PASSWORD` | Пароль БД | `postgres` |
| `DB_HOST` | Хост БД | `postgres` |
| `DB_PORT` | Порт БД | `5433` |
| `RABBIT_HOST` | Хост RabbitMQ | `rabbitmq` |
| `RABBIT_PORT` | Порт RabbitMQ | `5672` |
| `RABBIT_USER` | Пользователь RabbitMQ | `guest` |
| `RABBIT_PASSWORD` | Пароль RabbitMQ | `guest` |
| `RABBIT_VHOST` | Virtual host RabbitMQ | `/` |

## 📄 Лицензия

Этот проект создан в образовательных целях.
---
## 🤝 1.Почему RabbitMQ
RabbitMQ выбран в проекте, потому что он предназначен для надёжной обработки фоновых задач через модель очередей сообщений. В системе требуется передавать задания от API к отдельному worker-процессу с гарантией доставки, подтверждением обработки и возможностью повторной попытки при ошибках. RabbitMQ предоставляет эти механизмы из коробки (очереди, ack/nack, retry, маршрутизацию), легко интегрируется с Python и FastAPI и не требует сложной инфраструктуры. В отличие от Kafka, который ориентирован на потоковую обработку событий и хранение журналов сообщений, RabbitMQ лучше подходит именно для task-queue сценария, используемого в данном проекте.

## 🤝 2.Как бы вы масштабировали это решение

### Быстрое масштабирование

**1. Воркеры (самый простой способ):**
```bash
docker-compose up -d --scale worker=5
```
RabbitMQ автоматически распределит задачи между воркерами.

**2. API сервис:**
```bash
docker-compose up -d --scale api=3
```
Использовать nginx/traefik как load balancer.

**3. База данных:**
- Master-Slave репликация для чтения
- Индексы на `status`, `created_at`

**4. RabbitMQ:**
- Кластеризация для высокой доступности
- Quorum queues для надежности
- Мониторинг через Management API

### Дополнительные улучшения

- **Кэширование:** Redis для статусов задач
- **Мониторинг:** Prometheus + Grafana
- **Оркестрация:** Kubernetes (HPA) или Docker Swarm
- **Приоритеты:** Разделение на `tasks.high/normal/low`
- **DLQ:** Dead Letter Queue для проблемных задач

## ⚠️ 3.Потенциальные точки отказа

1. **PostgreSQL:** Single point of failure, нет репликации
2. **RabbitMQ:** Один брокер без кластеризации, возможна потеря сообщений
3. **Воркеры:** Нет автоматического перезапуска, задачи могут потеряться
4. **API:** Один инстанс без балансировки, нет health checks
5. **Сеть:** Нет retry механизмов для подключений


## 🚀 4.Улучшения для продакшена

### Критичные

1. **Высокая доступность:** Репликация PostgreSQL, кластер RabbitMQ, несколько инстансов API
2. **Надежность:** Health checks, graceful shutdown, retry с exponential backoff, DLQ
3. **Мониторинг:** Prometheus + Grafana, централизованное логирование (ELK/Loki), алерты, tracing
4. **Безопасность:** HTTPS/TLS, аутентификация (JWT/OAuth2), secrets management, rate limiting
5. **Производительность:** Кэширование (Redis), индексы в БД, оптимизация connection pooling

### Дополнительные

- **CI/CD:** Автоматические тесты и деплой
- **Backup:** Регулярные бэкапы БД и конфигураций
- **Disaster Recovery:** План восстановления
- **Testing:** Unit, integration, load тесты

# Automation Table Reservation

Система автоматизированного бронирования столов.
Проект построен на FastAPI, использует PostgreSQL, Redis, Kafka, Celery и SQLAlchemy. Поддерживает микросервисную архитектуру с возможностью масштабирования и мониторинга.

---

## Структура проекта

```text
.
├── alembic/                  # Скрипты миграций базы данных
├── docker/                   # Docker-базовые образы и зависимости
├── monitoring/               # Конфиги Prometheus, Grafana, Vector
├── scripts/                  # Скрипты запуска и тестирования
│   ├── start.sh
│   └── test.sh
├── src/                      # Основной код проекта
│   ├── application/          # Use-case слой, DTO, сервисы
│   ├── domain/               # Бизнес-логика, сущности, репозитории
│   └── infrastructure/       # Работа с БД, Celery, API, конфиги
├── tests/                    # Unit, integration, smoke тесты
├── Makefile                  # Команды для сборки, запуска и тестов
├── docker-compose.yml        # Compose для запуска всех сервисов
├── docker-compose.test.yml   # Compose для тестовой среды
├── requirements.txt          # Основные зависимости
├── README.md
└── alembic.ini               # Конфигурация Alembic
```

---

## Архитектура

* **FastAPI** — веб-фреймворк для API
* **PostgreSQL** — основная база данных
* **Redis** — брокер очередей для Celery
* **Kafka** — для событийной шины
* **Celery** — асинхронные задачи (уведомления, бронирования)
* **SQLAlchemy + Alembic** — ORM и миграции БД
* **Monitoring** — Prometheus, Grafana, Vector для метрик и логов
* **Docker & Docker Compose** — для контейнеризации и локальной разработки

Слои кода:

* **application/** — DTO, сервисы и use-case сценарии
* **domain/** — бизнес-сущности, репозитории и исключения
* **infrastructure/** — взаимодействие с БД, Celery, внешние API
* **presentation/** — REST API и обработка запросов

---

## Установка и подготовка

1. Клонируем репозиторий:

```bash
git clone <URL_репозитория>
cd automation_table_reservation
```

2. Установим зависимости для локальной разработки (Python 3.9+):

```bash
pip install -r requirements.txt
```

3. Сделаем скрипты исполняемыми:

```bash
chmod +x scripts/*.sh
chmod +x docker/build.sh
```

---

## Запуск проекта

### Через Makefile

```bash
# Собрать Docker-образы
make build

# Запустить все сервисы через Docker Compose
make up

# Остановить сервисы
make down
```

### Прямой запуск скриптом

```bash
# Локальный запуск API
./scripts/start.sh
```

### Docker Compose

```bash
docker-compose up --build
```

---

## Миграции базы данных (Alembic)

```bash
# Создать новую миграцию
alembic revision --autogenerate -m "Описание миграции"

# Применить миграции
alembic upgrade head

# Откатить миграции
alembic downgrade -1
```

---

## Тестирование

### Unit тесты

```bash
pytest tests/unit
```

### Integration тесты

```bash
pytest tests/integration
```

### Smoke тесты

```bash
pytest tests/smoke
```

### Через Makefile или скрипт

```bash
# Через Makefile
make test

# Через скрипт
./scripts/test.sh
```

---

## Мониторинг

* **Prometheus**: `monitoring/prometheus.yml`
* **Grafana**: `monitoring/grafana/dashboards/`
* **Vector**: `monitoring/vector.yaml`

Запуск мониторинга через Docker Compose:

```bash
docker-compose -f docker-compose.yml up -d monitoring
```

---

## Переменные окружения

Пример необходимых переменных (можно вынести в `.env` файл):

```text
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=reservation
REDIS_URL=redis://localhost:6379/0
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
```

---

## Лицензия

MIT License

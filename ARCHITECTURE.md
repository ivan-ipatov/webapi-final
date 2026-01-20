# Архитектура проекта: Network Devices Monitoring API

## 📁 Структура проекта

```
webapi/
├── app/                          # Основное приложение
│   ├── main.py                   # Точка входа, настройка FastAPI
│   ├── config.py                 # Конфигурация (настройки из .env)
│   │
│   ├── api/                      # REST API endpoints
│   │   ├── devices.py           # CRUD операции для устройств
│   │   └── tasks.py             # Управление фоновыми задачами
│   │
│   ├── db/                       # Работа с базой данных
│   │   └── database.py          # Настройка SQLAlchemy, сессии БД
│   │
│   ├── models/                   # SQLAlchemy модели (ORM)
│   │   └── device.py            # Модель Device (таблица devices)
│   │
│   ├── schemas/                  # Pydantic схемы (валидация данных)
│   │   └── device.py            # DeviceCreate, DeviceUpdate, DeviceResponse
│   │
│   ├── services/                 # Бизнес-логика
│   │   └── monitoring.py        # Сервис мониторинга устройств
│   │
│   ├── tasks/                    # Фоновые задачи
│   │   └── background.py        # Периодический мониторинг
│   │
│   ├── ws/                       # WebSocket
│   │   └── items.py            # WebSocket endpoint и менеджер соединений
│   │
│   └── nats/                     # NATS клиент
│       └── client.py             # Подключение, публикация, подписка
│
├── examples/                      # Примеры использования
│   ├── websocket_client.html     # HTML клиент для WebSocket
│   ├── nats_subscriber.py       # Пример подписки на NATS
│   ├── nats_publisher.py         # Пример публикации в NATS
│   └── api_examples.sh          # Примеры curl запросов
│
├── requirements.txt              # Зависимости Python
├── docker-compose.yml            # Docker Compose конфигурация
├── Dockerfile                    # Docker образ приложения
├── README.md                     # Документация
└── QUICKSTART.md                 # Быстрый старт
```

---

## 🏗️ Архитектура и взаимодействие компонентов

### 1. **Слой данных (Data Layer)**

**`app/db/database.py`**
- Создает асинхронный движок SQLAlchemy
- Настраивает сессии БД
- Dependency `get_db()` для получения сессии в endpoints

**`app/models/device.py`**
- SQLAlchemy модель `Device`
- Определяет структуру таблицы `devices`
- Поля: id, name, address, device_type, is_online, latency_ms, status_code, timestamps

**`app/schemas/device.py`**
- Pydantic схемы для валидации
- `DeviceCreate` - для создания
- `DeviceUpdate` - для обновления (опциональные поля)
- `DeviceResponse` - для ответов API

### 2. **Слой API (API Layer)**

**`app/api/devices.py`**
- REST API для управления устройствами
- Endpoints:
  - `GET /devices` - список устройств
  - `GET /devices/{id}` - получить устройство
  - `POST /devices` - создать устройство
  - `PATCH /devices/{id}` - обновить устройство
  - `DELETE /devices/{id}` - удалить устройство
- Публикует события в NATS при изменениях

**`app/api/tasks.py`**
- `POST /tasks/run` - принудительный запуск мониторинга

### 3. **Слой бизнес-логики (Service Layer)**

**`app/services/monitoring.py`**
- `MonitoringService` - сервис мониторинга
- Методы:
  - `check_device()` - проверка одного устройства (HTTP запрос через httpx)
  - `update_device_status()` - обновление статуса в БД
  - `monitor_all_devices()` - мониторинг всех устройств
- Публикует результаты в NATS

### 4. **Фоновые задачи (Background Tasks)**

**`app/tasks/background.py`**
- `background_monitoring_task()` - бесконечный цикл мониторинга
- Запускается при старте приложения
- Выполняется каждые N секунд (настраивается)

### 5. **WebSocket (Real-time Communication)**

**`app/ws/items.py`**
- `ConnectionManager` - управление WebSocket соединениями
- `websocket_endpoint()` - обработчик WebSocket подключений
- Endpoints: `/ws/devices`, `/ws/items`
- Получает события из NATS и отправляет клиентам

### 6. **NATS (Message Broker)**

**`app/nats/client.py`**
- `NATSClient` - обертка над NATS клиентом
- Методы:
  - `connect()` - подключение к NATS серверу
  - `publish()` - публикация сообщений
  - `subscribe()` - подписка на канал
- Используется для межсервисной коммуникации

### 7. **Главный файл (Main)**

**`app/main.py`**
- Создает FastAPI приложение
- Настраивает middleware (CORS)
- Подключает роутеры
- Управляет жизненным циклом (lifespan):
  - Startup: создание таблиц, подключение к NATS, запуск фоновой задачи
  - Shutdown: отключение от NATS, закрытие БД

---

## 🔄 Поток данных в приложении

### Сценарий 1: Создание устройства

```
1. Клиент → POST /devices → API endpoint
2. API → Валидация (Pydantic schema)
3. API → Сохранение в БД (SQLAlchemy)
4. API → Публикация события в NATS
5. NATS → WebSocket Manager → Broadcast всем клиентам
6. WebSocket → Браузер получает обновление
```

### Сценарий 2: Фоновая задача мониторинга

```
1. Background Task → Запуск каждые 60 секунд
2. Task → Получение всех устройств из БД
3. Task → Для каждого устройства:
   a. HTTP запрос через httpx
   b. Измерение latency
   c. Обновление статуса в БД
   d. Публикация события в NATS
4. NATS → WebSocket Manager → Broadcast
5. WebSocket → Браузер получает обновление статуса
```

### Сценарий 3: WebSocket подключение

```
1. Браузер → WS /ws/devices → WebSocket endpoint
2. ConnectionManager → Добавление соединения
3. Подписка на NATS канал (если еще не подписаны)
4. При получении события из NATS → Broadcast всем клиентам
5. Браузер → Получение real-time обновлений
```

---

## 🎯 Ключевые технологии и паттерны

### Технологии:
- **FastAPI** - асинхронный веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **SQLite** - база данных
- **httpx** - асинхронные HTTP запросы
- **NATS** - брокер сообщений
- **WebSocket** - real-time коммуникация
- **Pydantic** - валидация данных

### Паттерны:
- **Dependency Injection** - `Depends(get_db)`
- **Repository Pattern** - работа с БД через модели
- **Service Layer** - бизнес-логика в сервисах
- **Pub/Sub** - NATS для событий
- **Connection Manager** - управление WebSocket соединениями
- **Background Tasks** - асинхронные фоновые задачи

---

## 📊 Схема взаимодействия компонентов

```
┌─────────────┐
│   Клиент    │
│  (Браузер)  │
└──────┬──────┘
       │ HTTP/WebSocket
       ▼
┌─────────────────────────────────────┐
│         FastAPI Application         │
│  ┌──────────┐      ┌─────────────┐ │
│  │ REST API │      │  WebSocket  │ │
│  └────┬─────┘      └──────┬──────┘ │
│       │                    │        │
│  ┌────▼────────────────────▼──────┐ │
│  │      Service Layer             │ │
│  │  (MonitoringService)            │ │
│  └────┬───────────────────────────┘ │
│       │                              │
│  ┌────▼──────┐  ┌──────────────┐   │
│  │    DB     │  │     NATS      │   │
│  │ (SQLite)  │  │   (Broker)    │   │
│  └──────────┘  └───────┬──────┘   │
│                         │           │
│              ┌──────────▼──────┐   │
│              │ Background Task │   │
│              │  (Monitoring)   │   │
│              └──────────────────┘   │
└─────────────────────────────────────┘
```

---

## 🔐 Управление жизненным циклом (Lifespan)

### Startup (при запуске):
1. Создание таблиц БД
2. Подключение к NATS
3. Подписка на NATS канал
4. Запуск фоновой задачи мониторинга

### Shutdown (при остановке):
1. Отключение от NATS
2. Закрытие соединений с БД
3. Остановка фоновых задач

---

## 📝 Конфигурация

**`app/config.py`**
- Настройки из переменных окружения (.env)
- Database URL
- NATS URL и канал
- Интервал фоновой задачи
- Таймауты

---

## 🚀 Запуск и развертывание

1. **Локально**: `uvicorn app.main:app --reload`
2. **Docker**: `docker-compose up`
3. **Требования**: NATS сервер должен быть запущен

---

## 📚 Дополнительные файлы

- **examples/** - примеры использования API, WebSocket, NATS
- **README.md** - полная документация
- **QUICKSTART.md** - быстрый старт
- **docker-compose.yml** - оркестрация сервисов







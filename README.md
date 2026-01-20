# Network Devices Monitoring API

Асинхронный backend-сервис на FastAPI для мониторинга сетевых устройств и серверов.

## Возможности

- ✅ **REST API** для управления устройствами (CRUD операции)
- ✅ **WebSocket** для real-time обновлений статуса устройств
- ✅ **Фоновая задача** для периодического мониторинга устройств
- ✅ **Принудительный запуск** задачи мониторинга через API
- ✅ **Интеграция с NATS** для публикации и подписки на события
- ✅ **Асинхронная работа с БД** (SQLite через SQLAlchemy)

## Технологический стек

- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **SQLite** - база данных
- **httpx** - асинхронные HTTP запросы
- **NATS** - брокер сообщений
- **WebSocket** - real-time коммуникация
- **Pydantic** - валидация данных

## Установка и запуск

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Запуск NATS сервера

#### Вариант 1: Docker

```bash
docker run -d --name nats-server -p 4222:4222 -p 8222:8222 nats:latest
```

#### Вариант 2: Локальная установка

Скачайте и установите NATS сервер с [официального сайта](https://nats.io/download/).

Запустите:
```bash
nats-server
```

### 3. Настройка окружения (опционально)

Создайте файл `.env` в корне проекта:

```env
DATABASE_URL=sqlite+aiosqlite:///./monitoring.db
NATS_URL=nats://localhost:4222
NATS_CHANNEL=devices.updates
TASK_INTERVAL_SECONDS=60
DEFAULT_TIMEOUT=5.0
```

### 4. Запуск приложения

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: http://localhost:8000

## API Документация

После запуска приложения доступна интерактивная документация:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## REST API Endpoints

### Устройства

- `GET /devices` - Получить список всех устройств
- `GET /devices/{id}` - Получить устройство по ID
- `POST /devices` - Создать новое устройство
- `PATCH /devices/{id}` - Обновить устройство
- `DELETE /devices/{id}` - Удалить устройство

### Задачи

- `POST /tasks/run` - Принудительно запустить задачу мониторинга

### WebSocket

- `WS /ws/devices` - WebSocket endpoint для real-time обновлений

## Примеры использования

### Создание устройства

```bash
curl -X POST "http://localhost:8000/devices" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google DNS",
    "address": "https://8.8.8.8",
    "device_type": "dns_server"
  }'
```

### Получение списка устройств

```bash
curl "http://localhost:8000/devices"
```

### Запуск задачи мониторинга

```bash
curl -X POST "http://localhost:8000/tasks/run"
```

### WebSocket подключение (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/devices');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};

ws.onopen = () => {
  console.log('WebSocket connected');
};
```

### WebSocket подключение (Python)

```python
import asyncio
import websockets
import json

async def connect():
    uri = "ws://localhost:8000/ws/devices"
    async with websockets.connect(uri) as websocket:
        while True:
            message = await websocket.recv()
            data = json.loads(message)
            print(f"Received: {data}")

asyncio.run(connect())
```

## NATS

### Публикация сообщений

Приложение автоматически публикует события в NATS канал `devices.updates` при:
- Создании устройства
- Обновлении устройства
- Удалении устройства
- Мониторинге устройства

### Подписка на события (Python)

```python
import asyncio
from nats.aio.client import Client as NATS

async def subscribe():
    nc = NATS()
    await nc.connect(servers=["nats://localhost:4222"])
    
    async def message_handler(msg):
        data = msg.data.decode()
        print(f"Received: {data}")
    
    await nc.subscribe("devices.updates", cb=message_handler)
    
    # Держим соединение открытым
    await asyncio.sleep(3600)
    await nc.close()

asyncio.run(subscribe())
```

## Структура проекта

```
webapi/
├── app/
│   ├── api/
│   │   ├── devices.py      # REST API для устройств
│   │   └── tasks.py        # REST API для задач
│   ├── db/
│   │   └── database.py     # Настройка БД
│   ├── models/
│   │   └── device.py       # Модели SQLAlchemy
│   ├── schemas/
│   │   └── device.py       # Pydantic схемы
│   ├── services/
│   │   └── monitoring.py   # Сервис мониторинга
│   ├── tasks/
│   │   └── background.py   # Фоновая задача
│   ├── ws/
│   │   └── items.py        # WebSocket endpoint
│   ├── nats/
│   │   └── client.py       # NATS клиент
│   ├── config.py           # Конфигурация
│   └── main.py             # Главный файл приложения
├── requirements.txt
├── README.md
└── docker-compose.yml
```

## Docker Compose

Для удобного запуска всего стека можно использовать `docker-compose.yml`:

```bash
docker-compose up -d
```

Это запустит:
- NATS сервер
- FastAPI приложение

## Мониторинг

Фоновая задача автоматически запускается каждые 60 секунд (настраивается через `TASK_INTERVAL_SECONDS`).

Задача:
1. Получает список всех устройств из БД
2. Для каждого устройства делает HTTP запрос
3. Измеряет задержку (latency)
4. Обновляет статус в БД
5. Публикует событие в NATS
6. WebSocket клиенты получают обновления в реальном времени

## Отчет

### Выполненные требования:

1. ✅ REST API с CRUD операциями для устройств
2. ✅ WebSocket endpoint для real-time обновлений
3. ✅ Фоновая задача с периодическим запуском
4. ✅ Принудительный запуск задачи через API
5. ✅ Интеграция с NATS (публикация и подписка)
6. ✅ Асинхронная работа с SQLite через SQLAlchemy
7. ✅ Использование httpx для HTTP запросов
8. ✅ Документация API (Swagger)
9. ✅ README с инструкциями

### Скриншоты

Для демонстрации работы:

1. **Swagger UI**: Откройте http://localhost:8000/docs
2. **WebSocket**: Используйте браузерную консоль или Postman для подключения к `ws://localhost:8000/ws/devices`
3. **NATS**: Запустите subscriber скрипт для просмотра сообщений

## Лицензия

MIT


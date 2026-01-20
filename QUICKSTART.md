# Быстрый старт

## 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

## 2. Запуск NATS сервера

### Вариант A: Docker
```bash
docker run -d --name nats-server -p 4222:4222 nats:latest
```

### Вариант B: Локально
Скачайте NATS с https://nats.io/download/ и запустите:
```bash
nats-server
```

## 3. Запуск приложения

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 4. Проверка работы

1. Откройте Swagger UI: http://localhost:8000/docs
2. Создайте устройство через API
3. Откройте `examples/websocket_client.html` в браузере для WebSocket подключения
4. Запустите `python examples/nats_subscriber.py` в отдельном терминале для просмотра NATS сообщений

## 5. Примеры использования

См. файл `examples/api_examples.sh` для примеров curl запросов.







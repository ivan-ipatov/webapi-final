import logging
from fastapi import FastAPI, WebSocket

from app.api import devices, tasks
from app.config import settings
from app.db.database import Base, engine
from app.nats.client import nats_client
from app.tasks.background import start_background_task
from app.ws.items import websocket_endpoint

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
)


@app.on_event("startup")
async def startup_event():
    """Инициализация приложения при старте."""
    # Создаем таблицы, если их еще нет
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Подключаемся к NATS
    await nats_client.connect()

    # Запускаем фоновую задачу мониторинга
    await start_background_task()
    logger.info("Application startup completed")


@app.on_event("shutdown")
async def shutdown_event():
    """Корректно завершаем соединения при остановке сервера."""
    await nats_client.disconnect()
    logger.info("Application shutdown completed")


# REST API маршруты
app.include_router(devices.router)
app.include_router(tasks.router)


# WebSocket endpoint
@app.websocket("/ws/devices")
async def devices_websocket(websocket: WebSocket):
    await websocket_endpoint(websocket)

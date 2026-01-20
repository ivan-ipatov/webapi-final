import asyncio
import logging
from app.services.monitoring import monitoring_service
from app.db.database import AsyncSessionLocal
from app.config import settings

logger = logging.getLogger(__name__)


async def background_monitoring_task():
    """Фоновая задача для периодического мониторинга устройств"""
    while True:
        try:
            async with AsyncSessionLocal() as db:
                await monitoring_service.monitor_all_devices(db)
        except Exception as e:
            logger.error(f"Error in background monitoring task: {e}")
        
        # Ждем указанный интервал
        await asyncio.sleep(settings.task_interval_seconds)


async def start_background_task():
    """Запуск фоновой задачи"""
    logger.info(f"Starting background monitoring task (interval: {settings.task_interval_seconds}s)")
    asyncio.create_task(background_monitoring_task())







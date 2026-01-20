from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.services.monitoring import monitoring_service
from app.schemas.device import DeviceMonitoringResult
import asyncio
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/run")
async def run_monitoring_task(db: AsyncSession = Depends(get_db)):
    """Принудительно запустить задачу мониторинга"""
    if monitoring_service.is_running:
        raise HTTPException(
            status_code=409,
            detail="Monitoring task is already running"
        )
    
    # Запускаем задачу в фоне
    asyncio.create_task(monitoring_service.monitor_all_devices(db))
    
    return {
        "message": "Monitoring task started",
        "status": "running"
    }







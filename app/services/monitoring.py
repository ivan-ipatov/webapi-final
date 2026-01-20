import asyncio
import time
import httpx
from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.device import Device
from app.schemas.device import DeviceMonitoringResult
from app.nats.client import nats_client
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class MonitoringService:
    def __init__(self):
        self.is_running = False
    
    def _normalize_address(self, address: str) -> str:
        """Нормализация адреса - добавляет протокол, если отсутствует"""
        address = address.strip()
        if not address.startswith(('http://', 'https://')):
            # Пробуем сначала https, если не получится - http
            return f"https://{address}"
        return address
    
    async def check_device(self, device: Device) -> DeviceMonitoringResult:
        """Проверка одного устройства"""
        start_time = time.time()
        is_online = False
        status_code = None
        latency_ms = None
        
        try:
            # Нормализуем адрес
            normalized_address = self._normalize_address(device.address)
            
            # Пытаемся сделать HTTP запрос
            async with httpx.AsyncClient(timeout=settings.default_timeout) as client:
                try:
                    # Пробуем сначала https, если не получится - http
                    if normalized_address.startswith('https://'):
                        try:
                            response = await client.get(normalized_address, follow_redirects=True)
                            is_online = True
                            status_code = response.status_code
                        except (httpx.ConnectError, httpx.TimeoutException):
                            # Пробуем http
                            http_address = normalized_address.replace('https://', 'http://')
                            try:
                                response = await client.get(http_address, follow_redirects=True)
                                is_online = True
                                status_code = response.status_code
                            except (httpx.ConnectError, httpx.TimeoutException, httpx.RequestError):
                                is_online = False
                    else:
                        response = await client.get(normalized_address, follow_redirects=True)
                        is_online = True
                        status_code = response.status_code
                except (httpx.ConnectError, httpx.TimeoutException, httpx.RequestError):
                    is_online = False
                
                latency_ms = (time.time() - start_time) * 1000  # Конвертируем в миллисекунды
                
        except Exception as e:
            logger.error(f"Error checking device {device.address}: {e}")
            is_online = False
            latency_ms = (time.time() - start_time) * 1000
        
        return DeviceMonitoringResult(
            device_id=device.id,
            is_online=is_online,
            latency_ms=round(latency_ms, 2) if latency_ms else None,
            status_code=status_code,
            timestamp=datetime.now()
        )
    
    async def update_device_status(self, db: AsyncSession, result: DeviceMonitoringResult):
        """Обновление статуса устройства в БД"""
        try:
            stmt = select(Device).where(Device.id == result.device_id)
            result_query = await db.execute(stmt)
            device = result_query.scalar_one_or_none()
            
            if device:
                device.is_online = result.is_online
                device.latency_ms = result.latency_ms
                device.status_code = result.status_code
                device.last_check = result.timestamp
                await db.commit()
                await db.refresh(device)
                logger.info(f"Updated device {device.name} (ID: {device.id})")
        except Exception as e:
            logger.error(f"Error updating device status: {e}")
            await db.rollback()
    
    async def monitor_all_devices(self, db: AsyncSession):
        """Мониторинг всех устройств"""
        if self.is_running:
            logger.warning("Monitoring task is already running")
            return
        
        self.is_running = True
        logger.info("Starting monitoring task...")
        
        try:
            # Получаем все устройства
            stmt = select(Device)
            result = await db.execute(stmt)
            devices: List[Device] = result.scalars().all()
            
            if not devices:
                logger.info("No devices to monitor")
                return
            
            logger.info(f"Monitoring {len(devices)} devices...")
            
            # Проверяем каждое устройство
            for device in devices:
                try:
                    result = await self.check_device(device)
                    await self.update_device_status(db, result)
                    
                    # Публикуем событие в NATS
                    event_data = {
                        "event_type": "device_monitored",
                        "device_id": result.device_id,
                        "is_online": result.is_online,
                        "latency_ms": result.latency_ms,
                        "status_code": result.status_code,
                        "timestamp": result.timestamp.isoformat()
                    }
                    await nats_client.publish(settings.nats_channel, event_data)
                    
                    # Небольшая задержка между проверками
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    logger.error(f"Error monitoring device {device.id}: {e}")
            
            logger.info("Monitoring task completed")
            
        except Exception as e:
            logger.error(f"Error in monitoring task: {e}")
        finally:
            self.is_running = False


# Глобальный экземпляр сервиса
monitoring_service = MonitoringService()


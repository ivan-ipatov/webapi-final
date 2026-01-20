from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Получить список всех устройств"""
    stmt = select(Device).offset(skip).limit(limit)
    result = await db.execute(stmt)
    devices = result.scalars().all()
    return devices


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """Получить устройство по ID"""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return device


@router.post("/", response_model=DeviceResponse, status_code=201)
async def create_device(device_data: DeviceCreate, db: AsyncSession = Depends(get_db)):
    """Создать новое устройство"""
    # Проверяем, не существует ли уже устройство с таким адресом
    stmt = select(Device).where(Device.address == device_data.address)
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(status_code=400, detail="Device with this address already exists")
    
    device = Device(**device_data.model_dump())
    db.add(device)
    await db.commit()
    await db.refresh(device)
    
    # Публикуем событие в NATS
    from app.nats.client import nats_client
    from app.config import settings
    event_data = {
        "event_type": "device_created",
        "device_id": device.id,
        "name": device.name,
        "address": device.address
    }
    await nats_client.publish(settings.nats_channel, event_data)
    
    return device


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device_data: DeviceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Обновить устройство"""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Обновляем только переданные поля
    update_data = device_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(device, field, value)
    
    await db.commit()
    await db.refresh(device)
    
    # Публикуем событие в NATS
    from app.nats.client import nats_client
    from app.config import settings
    event_data = {
        "event_type": "device_updated",
        "device_id": device.id,
        "name": device.name,
        "address": device.address
    }
    await nats_client.publish(settings.nats_channel, event_data)
    
    return device


@router.delete("/{device_id}", status_code=204)
async def delete_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """Удалить устройство"""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    device_id_for_event = device.id
    await db.delete(device)
    await db.commit()
    
    # Публикуем событие в NATS
    from app.nats.client import nats_client
    from app.config import settings
    event_data = {
        "event_type": "device_deleted",
        "device_id": device_id_for_event
    }
    await nats_client.publish(settings.nats_channel, event_data)
    
    return None







from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class DeviceBase(BaseModel):
    name: str = Field(..., description="Название устройства")
    address: str = Field(..., description="IP адрес или URL")
    device_type: str = Field(default="server", description="Тип устройства")


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    device_type: Optional[str] = None


class DeviceResponse(DeviceBase):
    id: int
    is_online: bool
    latency_ms: Optional[float] = None
    last_check: Optional[datetime] = None
    status_code: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DeviceMonitoringResult(BaseModel):
    device_id: int
    is_online: bool
    latency_ms: Optional[float] = None
    status_code: Optional[int] = None
    timestamp: datetime







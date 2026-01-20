from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    address = Column(String, nullable=False, unique=True, index=True)  # IP или URL
    device_type = Column(String, default="server")  # server, router, switch, etc.
    
    # Мониторинг данные
    is_online = Column(Boolean, default=False)
    latency_ms = Column(Float, nullable=True)  # Задержка в миллисекундах
    last_check = Column(DateTime(timezone=True), nullable=True)
    status_code = Column(Integer, nullable=True)  # HTTP статус код, если применимо
    
    # Метаданные
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())







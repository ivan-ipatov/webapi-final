import json
import asyncio
from typing import Optional, Callable
import nats
from nats.aio.client import Client as NATS
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class NATSClient:
    def __init__(self):
        self.nc: Optional[NATS] = None
        self.is_connected = False
    
    async def connect(self):
        """Подключение к NATS серверу"""
        try:
            self.nc = await nats.connect(servers=[settings.nats_url])
            self.is_connected = True
            logger.info(f"Connected to NATS at {settings.nats_url}")
        except Exception as e:
            logger.error(f"Failed to connect to NATS: {e}")
            self.is_connected = False
    
    async def disconnect(self):
        """Отключение от NATS сервера"""
        if self.nc and self.is_connected:
            await self.nc.close()
            self.is_connected = False
            logger.info("Disconnected from NATS")
    
    async def publish(self, subject: str, data: dict):
        """Публикация сообщения в NATS"""
        if not self.is_connected or not self.nc:
            logger.warning("NATS not connected, skipping publish")
            return
        
        try:
            message = json.dumps(data).encode()
            await self.nc.publish(subject, message)
            logger.debug(f"Published to {subject}: {data}")
        except Exception as e:
            logger.error(f"Failed to publish to NATS: {e}")
    
    async def subscribe(self, subject: str, callback: Callable):
        """Подписка на канал NATS"""
        if not self.is_connected or not self.nc:
            logger.warning("NATS not connected, cannot subscribe")
            return
        
        try:
            async def message_handler(msg):
                try:
                    data = json.loads(msg.data.decode())
                    await callback(data)
                except Exception as e:
                    logger.error(f"Error processing NATS message: {e}")
            
            sub = await self.nc.subscribe(subject, cb=message_handler)
            logger.info(f"Subscribed to {subject}")
            return sub
        except Exception as e:
            logger.error(f"Failed to subscribe to NATS: {e}")


# Глобальный экземпляр клиента
nats_client = NATSClient()


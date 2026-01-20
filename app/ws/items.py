from fastapi import WebSocket, WebSocketDisconnect
from typing import List
import json
import logging
from app.nats.client import nats_client
from app.config import settings

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message to WebSocket: {e}")
    
    async def broadcast(self, message: dict):
        """Отправка сообщения всем подключенным клиентам"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to WebSocket: {e}")
                disconnected.append(connection)
        
        # Удаляем отключенные соединения
        for conn in disconnected:
            self.disconnect(conn)


manager = ConnectionManager()


async def nats_message_handler(data: dict):
    """Обработчик сообщений из NATS для отправки в WebSocket"""
    await manager.broadcast(data)


async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint для real-time обновлений"""
    await manager.connect(websocket)
    
    # Подписываемся на NATS, если еще не подписаны
    if nats_client.is_connected:
        await nats_client.subscribe(settings.nats_channel, nats_message_handler)
    
    try:
        # Отправляем приветственное сообщение
        await manager.send_personal_message({
            "type": "connection",
            "message": "Connected to monitoring WebSocket",
            "channel": settings.nats_channel
        }, websocket)
        
        # Ожидаем сообщения от клиента (можно использовать для ping/pong)
        while True:
            try:
                data = await websocket.receive_text()
                # Эхо-ответ (опционально)
                await manager.send_personal_message({
                    "type": "echo",
                    "received": data
                }, websocket)
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)







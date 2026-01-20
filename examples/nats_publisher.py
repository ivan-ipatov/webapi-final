"""
Пример публикации сообщений в NATS канал
"""
import asyncio
import json
from datetime import datetime
import nats


async def main():
    try:
        # Подключаемся к NATS
        nc = await nats.connect(servers=["nats://localhost:4222"])
        print("Connected to NATS")
        
        # Публикуем тестовое сообщение
        message = {
            "event_type": "test_event",
            "message": "This is a test message from publisher",
            "timestamp": datetime.now().isoformat()
        }
        
        await nc.publish("devices.updates", json.dumps(message).encode())
        print(f"Published message: {message}")
        
        await asyncio.sleep(1)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'nc' in locals():
            await nc.close()
        print("Disconnected from NATS")


if __name__ == "__main__":
    asyncio.run(main())


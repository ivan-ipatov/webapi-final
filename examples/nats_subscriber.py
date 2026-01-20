"""
Пример подписчика на NATS канал для мониторинга событий устройств
"""
import asyncio
import json
import nats


async def main():
    try:
        # Подключаемся к NATS
        nc = await nats.connect(servers=["nats://localhost:4222"])
        print("Connected to NATS")
        
        async def message_handler(msg):
            """Обработчик сообщений из NATS"""
            try:
                data = json.loads(msg.data.decode())
                print(f"\n[{data.get('timestamp', 'N/A')}] Event: {data.get('event_type', 'unknown')}")
                print(f"Data: {json.dumps(data, indent=2, ensure_ascii=False)}")
            except Exception as e:
                print(f"Error processing message: {e}")
        
        # Подписываемся на канал
        sub = await nc.subscribe("devices.updates", cb=message_handler)
        print("Subscribed to 'devices.updates' channel")
        print("Waiting for messages... (Press Ctrl+C to exit)")
        
        # Держим соединение открытым
        await asyncio.sleep(3600)
        
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'nc' in locals():
            await nc.close()
        print("Disconnected from NATS")


if __name__ == "__main__":
    asyncio.run(main())


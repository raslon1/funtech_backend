import asyncio
import json
import os

from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaConnectionError

from app.infrastructure.celery_app import process_order_task


async def main() -> None:
    bootstrap = os.getenv("KAFKA_BROKER", "kafka:9092")
    topic = os.getenv("KAFKA_TOPIC", "new_order")

    # Пытаемся подключиться с повторными попытками
    max_retries = 30
    delay = 2

    for attempt in range(max_retries):
        try:
            consumer = AIOKafkaConsumer(
                topic,
                bootstrap_servers=bootstrap,
                group_id="orders-consumer",
                auto_offset_reset="earliest",
            )
            await consumer.start()
            print(f"Consumer started, listening to topic: {topic}")

            # Успешно подключились, начинаем обработку сообщений
            try:
                async for msg in consumer:
                    payload = json.loads(msg.value.decode())
                    order_id = payload.get("order_id")
                    if order_id:
                        process_order_task.delay(order_id)
                        print(f"Order {order_id} sent to Celery for processing")
            except Exception as e:
                print(f"Error processing messages: {e}")
                raise
            finally:
                await consumer.stop()
            return  # Успешно завершили работу

        except (KafkaConnectionError, Exception) as e:
            if attempt < max_retries - 1:
                print(
                    f"Waiting for Kafka... (attempt {attempt + 1}/{max_retries}): {e}"
                )
                await asyncio.sleep(delay)
            else:
                print(f"Failed to connect to Kafka after {max_retries} attempts: {e}")
                raise


if __name__ == "__main__":
    asyncio.run(main())

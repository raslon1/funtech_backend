import asyncio
import json
from typing import Any, Awaitable, Callable

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer


async def make_producer(bootstrap_servers: str) -> AIOKafkaProducer:
    producer = AIOKafkaProducer(bootstrap_servers=bootstrap_servers)
    await producer.start()
    return producer


async def make_consumer(
    bootstrap_servers: str, topic: str, group_id: str = "orders-consumer"
) -> AIOKafkaConsumer:
    consumer = AIOKafkaConsumer(
        topic,
        bootstrap_servers=bootstrap_servers,
        group_id=group_id,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    await consumer.start()
    return consumer


async def publish_order(producer: AIOKafkaProducer, topic: str, payload: dict) -> None:
    await producer.send_and_wait(topic, json.dumps(payload).encode())


async def consume_loop(
    consumer: AIOKafkaConsumer,
    handler: Callable[[dict], Awaitable[Any]],
    stop_event: asyncio.Event,
) -> None:
    try:
        async for msg in consumer:
            data = json.loads(msg.value.decode())
            await handler(data)
            if stop_event.is_set():
                break
    finally:
        await consumer.stop()

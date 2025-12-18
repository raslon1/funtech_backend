from typing import Optional

from redis.asyncio import Redis


def make_redis_client(host: str, port: int, db: int) -> Redis:
    return Redis(host=host, port=port, db=db, decode_responses=True)


async def get_order_cache(redis: Redis, order_id: str) -> Optional[str]:
    return await redis.get(f"order:{order_id}")


async def set_order_cache(
    redis: Redis, order_id: str, payload: str, ttl_seconds: int = 300
) -> None:
    await redis.set(f"order:{order_id}", payload, ex=ttl_seconds)

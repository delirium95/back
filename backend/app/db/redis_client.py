import logging

import redis.asyncio as aioredis

from app.core import app_settings


class RedisClient:
    def __init__(self):
        self.client = aioredis.from_url(
            app_settings.redis.redis_url, db=0, decode_responses=False
        )

    async def check_connection(self):
        try:
            if await self.client.ping():
                logging.info("Redis connection is established")
                return True
        except ConnectionError:
            logging.error("Redis is not connected")
            return False

    async def get_client(self):
        if not await self.check_connection():
            logging.error("Redis is not connected")
            raise ConnectionError("Redis is not connected")
        return self.client

    async def close_connection(self):
        if self.client:
            await self.client.aclose()
            self.client = None
            logging.info("Redis connection closed")

    async def get(self, key):
        return await self.client.get(key)

    async def set(self, key, value, expire: int = 0):
        return await self.client.set(key, value, ex=expire if expire > 0 else None)

    async def delete(self, key):
        return await self.client.delete(key)


async def get_redis_dependency():
    redis = RedisClient()
    try:
        client = await redis.get_client()
        yield client
    finally:
        await redis.close_connection()

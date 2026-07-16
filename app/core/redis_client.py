from collections import OrderedDict

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import REDIS_URL
from app.core.logger import logger


class RedisClient:

    def __init__(self):

        self.redis = None

        self.local_cache = OrderedDict()

        self.local_limit = 5000

    async def connect(self):

        try:

            self.redis = Redis.from_url(
                REDIS_URL,
                decode_responses=True,
                health_check_interval=30
            )

            await self.redis.ping()

            logger.info(
                "✅ Redis connected"
            )

        except Exception as e:

            logger.error(
                f"❌ Redis connection failed: {e}"
            )

            self.redis = None

    async def close(self):

        if self.redis:
            await self.redis.close()

    async def setnx(
        self,
        key: str,
        ttl: int
    ) -> bool:

        if not self.redis:

            if key in self.local_cache:
                return False

            self.local_cache[key] = 1

            while (
                len(self.local_cache)
                > self.local_limit
            ):
                self.local_cache.popitem(
                    last=False
                )

            logger.warning(
                "Redis unavailable -> local dedupe cache used"
            )

            return True

        try:

            result = await self.redis.set(
                key,
                "1",
                ex=ttl,
                nx=True
            )

            return bool(result)

        except RedisError as e:

            logger.error(
                f"Redis SETNX error: {e}"
            )

            return False
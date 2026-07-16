import asyncio
import time
import random


class RateLimiter:
    def __init__(self):
        self.last_send = 0
        self.min_delay = 2.5

    async def wait(self):
        now = time.time()

        wait_time = self.min_delay - (now - self.last_send)

        if wait_time > 0:
            await asyncio.sleep(wait_time + random.uniform(0, 0.5))

        self.last_send = time.time()
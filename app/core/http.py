import aiohttp

from app.core.logger import logger


class HTTPSession:

    def __init__(self):
        self.session = None

    async def start(self):

        timeout = aiohttp.ClientTimeout(
            total=30
        )

        self.session = aiohttp.ClientSession(
            timeout=timeout
        )

        logger.info("🟢 HTTP session started")

    async def close(self):

        if self.session:
            await self.session.close()

    async def get_json(self, url, **kwargs):

        async with self.session.get(
            url,
            **kwargs
        ) as response:

            return await response.json()


http_session = HTTPSession()
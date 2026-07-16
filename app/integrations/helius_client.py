import asyncio
import random

import aiohttp

from app.core.config import HELIUS_API_KEY
from app.core.logger import logger


class HeliusClient:

    BASE_URL = "https://api.helius.xyz/v0"

    def __init__(self):
        self.api_key = HELIUS_API_KEY

    async def get_latest_transactions(
        self,
        session: aiohttp.ClientSession,
        wallet: str
    ) -> list:

        url = (
            f"{self.BASE_URL}/addresses/"
            f"{wallet}/transactions"
            f"?api-key={self.api_key}"
        )

        retries = 5

        for attempt in range(retries):

            try:

                async with session.get(
                    url,
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as response:

                    if response.status == 429:

                        sleep_time = (
                            (2 ** attempt)
                            + random.uniform(0, 1)
                        )

                        logger.warning(
                            f"Helius rate limit. Sleep {sleep_time:.2f}s"
                        )

                        await asyncio.sleep(sleep_time)

                        continue

                    if response.status >= 500:

                        await asyncio.sleep(2)

                        continue

                    if response.status != 200:

                        text = await response.text()

                        logger.error(
                            f"Helius error {response.status}: {text}"
                        )

                        return []

                    return await response.json()

            except asyncio.TimeoutError:

                logger.warning(
                    f"Helius timeout: {wallet}"
                )

            except aiohttp.ClientError as e:

                logger.error(
                    f"Helius network error: {e}"
                )

            except Exception as e:

                logger.exception(
                    f"Unexpected helius error: {e}"
                )

            await asyncio.sleep(2)

        return []
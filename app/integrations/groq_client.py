import asyncio

import aiohttp

from app.core.config import GROQ_API_KEY
from app.core.logger import logger


class GroqClient:

    URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(
        self,
        session: aiohttp.ClientSession
    ):
        self.session = session

    async def generate(self, messages):

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages,
            "temperature": 0.6
        }

        retries = 3

        for attempt in range(retries):

            try:

                async with self.session.post(
                    self.URL,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:

                    if response.status == 429:

                        await asyncio.sleep(
                            2 ** attempt
                        )

                        continue

                    response.raise_for_status()

                    data = await response.json()

                    choices = data.get("choices")

                    if not choices:
                        return "AI temporarily unavailable"

                    return choices[0]["message"]["content"]

            except Exception as e:

                logger.error(
                    f"GROQ ERROR: {e}"
                )

                await asyncio.sleep(1)

        return "AI service unavailable"
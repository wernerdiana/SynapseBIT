from app.integrations.groq_client import GroqClient
from app.services.market_service import MarketService
from app.core.http import http_session
from app.core.logger import logger


class AIService:

    def __init__(self):
        self.market = MarketService()

    async def answer(self, text: str) -> str:

        if not text or not text.strip():
            return " Send a message."

        if not http_session.session:
            return " HTTP session unavailable."

        try:

            market = await self.market.get_context(
                http_session.session
            )

            system_prompt = f"""
You are Synapse AI.

You are a crypto market analyst and trading assistant.

Current market:
BTC = {market.get('btc', 0)}
SOL = {market.get('sol', 0)}

Rules:
- Be concise.
- Focus on crypto.
- Explain market concepts simply.
- Never invent prices.
- If unsure, say you don't know.
"""

            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": text
                }
            ]

            ai = GroqClient(
                http_session.session
            )

            return await ai.generate(messages)

        except Exception as e:

            logger.exception(
                f"AIService error: {e}"
            )

            return (
                " Synapse AI is temporarily unavailable."
            )
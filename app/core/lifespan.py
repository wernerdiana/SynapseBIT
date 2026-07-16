from app.core.logger import logger
from app.core.http import http_session


class Lifespan:

    async def start(self):
        logger.info("🟡 Starting infrastructure...")

        await http_session.start()

        logger.info("🟢 Infrastructure ready")

    async def stop(self):
        logger.info("🟡 Stopping infrastructure...")

        await http_session.close()

        logger.info("🟢 Infrastructure stopped")
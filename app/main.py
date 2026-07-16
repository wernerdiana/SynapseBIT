import asyncio
import os
import logging
import sys
import signal
import json
import traceback
import redis.asyncio as redis
from solders.keypair import Keypair

# Импорты
from app.core.http import http_session
from app.core.crypto import decrypt_key
from app.engine.pipeline import MoneyFlowPipeline
from app.engine.flow_engine import FlowEngine
from app.engine.cluster_engine import ClusterEngine
from app.engine.ingestion import IngestionLayer
from app.services.signal_scorer import SignalScorer
from app.engine.decision_engine import DecisionEngine
from app.trade_manager import TradeManager
from app.database.repositories.signal_repo import SignalRepo 

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', stream=sys.stdout)
logger = logging.getLogger("main")

async def shutdown(signal_received, loop, redis_task):
    logger.info(f" Получен сигнал {signal_received.name}. Завершение...")
    redis_task.cancel()
    if http_session:
        await http_session.close()
    loop.stop()

async def run_redis_listener(pipeline: MoneyFlowPipeline):
    redis_url = os.getenv("REDIS_URL", "redis://localhost")
    redis_client = redis.from_url(redis_url, decode_responses=True)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("whale_signals")
    logger.info("🚀 [Redis-Listener] Жду сигналы...")

    async for message in pubsub.listen():
        if message['type'] == 'message':
            try:
                data = json.loads(message['data'])
                await pipeline.process(data)
            except Exception as e:
                logger.error(f" Ошибка в пайплайне: {e}")

async def main():
    encrypted_key = os.getenv("ENCRYPTED_PRIVATE_KEY")
    is_paper_mode = os.getenv("PAPER_MODE", "true").lower() == "true"
    
    if not encrypted_key:
        logger.error(" CRITICAL: Нет ENCRYPTED_PRIVATE_KEY в .env!")
        return

    await http_session.start()
    
    try:
        decrypted_bytes = decrypt_key(encrypted_key)
        
        logger.info(f"DEBUG: Дешифровка успешна. Длина байтов: {len(decrypted_bytes)}")
        logger.info(f"DEBUG: Первые 4 байта (hex): {decrypted_bytes[:4].hex()}")
        
       
        keypair = Keypair.from_bytes(decrypted_bytes)
        logger.info(" Ключ успешно проинициализирован!")
        

    except Exception as e:
        logger.error(" ОШИБКА ЗАГРУЗКИ КЛЮЧА (ПОДРОБНОСТИ НИЖЕ):")
        traceback.print_exc() # Выведет полную трассировку ошибки
        return

    db_repo = SignalRepo() 
    pipeline = MoneyFlowPipeline(
        ingestion=IngestionLayer(),
        flow_engine=FlowEngine(),
        cluster_engine=ClusterEngine(),
        scorer=SignalScorer(),
        decision_engine=DecisionEngine(),
        trade_manager=TradeManager(
            rpc_url=os.getenv("RPC_URL", "https://api.mainnet-beta.solana.com"),
            keypair=keypair,
            http_session=http_session,
            db_repo=db_repo,
            paper_mode=is_paper_mode
        )
    )

    loop = asyncio.get_running_loop()
    listener_task = asyncio.create_task(run_redis_listener(pipeline))
    
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, lambda s=sig: asyncio.create_task(shutdown(s, loop, listener_task)))

    await listener_task

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
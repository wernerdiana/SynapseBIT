import asyncio
import logging
from app.integrations.helius_client import HeliusClient 
from app.services.trade_manager import TradeManager

logger = logging.getLogger(__name__)

class WhaleWorker:
    def __init__(self, signal_queue: asyncio.Queue, trade_manager: TradeManager, helius_client: HeliusClient):
        self.signal_queue = signal_queue
        self.trade_manager = trade_manager
        self.helius = helius_client
        self.running = True

    async def run(self):
        logger.info(" WhaleWorker успешно запущен и ждет сигналы из Rust...")
        
        while self.running:
            try:
                tx_hash = await self.signal_queue.get()
                logger.info(f" Получен новый сигнал из Rust! Хэш: {tx_hash}")

               
                tx_info = await self.helius.get_transaction_info(tx_hash)
                if not tx_info:
                    logger.warning(f" Не удалось вытащить инфу по транзакции {tx_hash}")
                    self.signal_queue.task_done()
                    continue

               
                token_mint = tx_info.get("token_mint") 
                if not token_mint:
                    logger.warning(f"ℹ Кит совершил транзакцию, но это не покупка нового токена. Пропускаем.")
                    self.signal_queue.task_done()
                    continue

               
                tx_data = {
                    "token_mint": token_mint,
                    "amount": 100000000  # Твои 0.1 SOL на сделку
                }

                trade_result = await self.trade_manager.execute_buy_with_retry(tx_data)
                
                if trade_result.get("status") == "success":
                    logger.info(f" СДЕЛКА ОБРАБОТАНА! Результат: {trade_result.get('tx')}")
                else:
                    logger.error(f" Не удалось скопировать сделку: {trade_result.get('message')}")

               
                self.signal_queue.task_done()

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f" Ошибка внутри главного цикла WhaleWorker: {e}", exc_info=True)
                await asyncio.sleep(1)  # Защита от бесконечного быстрого цикла при сбоях

    async def stop(self):
        logger.info(" Останавливаю WhaleWorker...")
        self.running = False

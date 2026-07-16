import logging
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solders.compute_budget import set_compute_unit_limit, set_compute_unit_price
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from app.integrations.jupiter_client import JupiterClient
from solders.rpc.config import RpcSendTransactionConfig as TxOpts

logger = logging.getLogger(__name__)

PRIORITY_FEE_MICRO_LAMPORTS = 100_000  
COMPUTE_UNIT_LIMIT = 200_000

class TradeManager:
    def __init__(self, rpc_url: str, keypair: Keypair, http_session, db_repo=None, paper_mode: bool = True):
        self.rpc_url = rpc_url
        self.keypair = keypair
        self.jupiter = JupiterClient(http_session.session)
        self.client = AsyncClient(rpc_url)
        self.paper_mode = paper_mode
        self.db = db_repo 

    async def execute_buy(self, tx_data: dict):
        try:
            token_mint = tx_data.get("token_mint")
            amount_lamports = tx_data.get("amount", 100000000)

            # 1. Получаем квоту
            quote = await self.jupiter.get_quote("So11111111111111111111111111111111111111112", token_mint, amount_lamports)
            if not quote:
                return {"status": "error", "message": "No quote"}

            # 2. Обработка (Paper или Реальная)
            if self.paper_mode:
                logger.info(f" [PAPER] Симуляция покупки {token_mint}")
                result_data = {"status": "success", "tx": "paper_stub", "type": "paper"}
            else:
                swap_data = await self.jupiter.get_swap_data(quote, str(self.keypair.pubkey()))
                if not swap_data:
                    return {"status": "error", "message": "No swap data"}

                raw_tx = swap_data["swapTransaction"]
                tx = VersionedTransaction.from_bytes(bytes(raw_tx))
                instructions = tx.message.instructions
                instructions.append(set_compute_unit_limit(COMPUTE_UNIT_LIMIT))
                instructions.append(set_compute_unit_price(PRIORITY_FEE_MICRO_LAMPORTS))
                tx = VersionedTransaction(tx.message, [self.keypair])

                # Отправка
                opts = TxOpts(skip_preflight=True, preflight_commitment="processed")
                result = await self.client.send_transaction(tx, opts=opts)
                result_data = {"status": "success", "tx": str(result.value), "type": "real"}
                logger.info(f" Успех: {result_data['tx']}")

            
            if self.db:
    
                signal_data = {
                    "wallet": tx_data.get("whale_address", "unknown_whale"), # Берем адрес кита из входящих данных
                    "signature": result_data["tx"],
                    "type": "buy",
                    "amount": amount_lamports
                }
                await self.db.save(signal_data) 
            
            return result_data

        except Exception as e:
            logger.error(f"❌ ОШИБКА: {e}")
            return {"status": "error", "message": str(e)}

    async def close(self):
        await self.client.close()
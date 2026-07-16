from app.integrations.helius_client import HeliusClient
from app.core.logger import logger


class WhaleDetector:

    MIN_SOL = 80

    DEX_KEYWORDS = (
        "jupiter",
        "raydium",
        "orca",
        "pump",
        "meteora"
    )

    def __init__(self):
        self.client = HeliusClient()

    async def analyze_wallet(self, session, wallet: str):

        txs = await self.client.get_latest_transactions(session, wallet)

        if not txs:
            return []

        signals = []

        for tx in txs:

            try:
                parsed = self._parse_transaction(wallet, tx)

                if parsed:
                    signals.append(parsed)

            except Exception as e:
                logger.exception(f"TX PARSE ERROR: {e}")

        logger.info(f"wallet={wallet} signals={len(signals)}")

        return signals

    def _parse_transaction(self, wallet: str, tx: dict):

        signature = tx.get("signature")
        if not signature:
            return None

        native_transfers = tx.get("nativeTransfers", [])
        token_transfers = tx.get("tokenTransfers", [])

        total_sol = self._extract_sol_volume(native_transfers)


        if total_sol < self.MIN_SOL:
            return None

        description = tx.get("description", "").lower()
        source = tx.get("source", "").lower()

        is_swap = any(dex in f"{description} {source}" for dex in self.DEX_KEYWORDS)

        token = self._extract_token(token_transfers)
        
        if token["symbol"] == "UNKNOWN":
            return None

        return {
            "wallet": wallet,
            "signature": signature,
            "type": "smart_swap" if is_swap else "large_transfer",
            "amount": round(total_sol, 4),
            "token_symbol": token["symbol"],
            "token_mint": token["mint"],
            "source": source,
            "description": description
        }

    def _extract_sol_volume(self, native_transfers):

        total = 0

        for t in native_transfers:
            total += t.get("amount", 0) / 1e9

        return total

    def _extract_token(self, token_transfers):

        if not token_transfers:
            return {"symbol": "UNKNOWN", "mint": None}

        first = token_transfers[0]

        return {
            "symbol": first.get("symbol", "UNKNOWN"),
            "mint": first.get("mint")
        }
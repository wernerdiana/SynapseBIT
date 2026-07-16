class FlowEngine:

    def classify(self, tx: dict):

        amount = tx.get("amount", 0)
        is_swap = tx.get("type") == "smart_swap"

        if amount < 5:
            return "noise"

        if is_swap and amount > 50:
            return "smart_accumulation"

        if amount > 200:
            return "whale_move"

        if tx.get("token_symbol") and amount > 20:
            return "rotation"

        return "noise"
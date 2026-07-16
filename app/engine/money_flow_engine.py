class MoneyFlowEngine:

    def classify(self, tx):

        amount = tx.get("amount", 0)

        if amount >= 200:
            return "WHALE_ACCUMULATION"

        if amount >= 50:
            return "SMART_ACCUMULATION"

        if amount >= 20:
            return "RETAIL_LEAD"

        return "NOISE"
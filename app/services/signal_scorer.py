class SignalScorer:

    def score(
        self,
        signal: dict,
        market: dict
    ):

        score = 0

        amount = signal["amount"]

        if amount >= 500:
            score += 45

        elif amount >= 100:
            score += 35

        elif amount >= 50:
            score += 25

        elif amount >= 20:
            score += 18

        elif amount >= 10:
            score += 12

        else:
            score += 5


        if signal["type"] == "smart_swap":
            score += 25

        token = signal.get(
            "token_symbol",
            ""
        )

        if token and token != "UNKNOWN":
            score += 10


        btc = market.get("btc", 0)

        if btc >= 120000:
            score += 15

        elif btc >= 90000:
            score += 10

        else:
            score += 5

        

        score = min(score, 100)

        return {
            "score": score,
            "label": self._label(score)
        }

    def _label(
        self,
        score: int
    ):

        if score >= 80:
            return "LEGENDARY"

        if score >= 60:
            return "ELITE"

        if score >= 40:
            return "STRONG"

        return "WEAK"
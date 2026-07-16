class SignalAnalyzer:

    def analyze(self, signal: dict, market: dict):

        amount = signal["amount"]

        strength = (
            "LOW" if amount < 5 else
            "MEDIUM" if amount < 20 else
            "HIGH"
        )

        market_bias = "neutral"

        if market["btc"] > 100000:
            market_bias = "risk-on"
        elif market["btc"] < 60000:
            market_bias = "risk-off"

        return {
            "strength": strength,
            "market_bias": market_bias,
            "summary": self._build_summary(signal, strength, market_bias)
        }

    def _build_summary(self, signal, strength, bias):

        return (
            f"WHALE MOVE DETECTED\n"
            f"Amount: {signal['amount']} SOL\n"
            f"Strength: {strength}\n"
            f"Market bias: {bias}\n"
        )
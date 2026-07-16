class RiskEngine:

    def analyze(self, token_data: dict):

        risk = 0

        if token_data.get("mint_authority"):
            risk += 30

        if token_data.get("freeze_authority"):
            risk += 30

        if token_data.get("top10_holders_percent", 0) > 50:
            risk += 20

        if token_data.get("liquidity_usd", 0) < 10000:
            risk += 25

        if token_data.get("sniper_percent", 0) > 25:
            risk += 20

        return {
            "risk_score": risk,
            "risk_label": self.label(risk)
        }

    def label(self, risk):

        if risk >= 70:
            return "EXTREME RISK"

        if risk >= 40:
            return "HIGH RISK"

        if risk >= 20:
            return "MEDIUM RISK"

        return "LOW RISK"
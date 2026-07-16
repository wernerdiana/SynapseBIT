class WalletRanker:

    def rank(self, stats: dict):

        score = 0

        pnl = stats.get("pnl", 0)
        winrate = stats.get("winrate", 0)
        avg_hold = stats.get("avg_hold_minutes", 0)

        if pnl > 100000:
            score += 40

        elif pnl > 20000:
            score += 25

        if winrate > 70:
            score += 35

        elif winrate > 55:
            score += 20

        if avg_hold < 60:
            score += 15

        label = self.label(score)

        return {
            "score": score,
            "label": label
        }

    def label(self, score):

        if score >= 80:
            return "SMART MONEY ELITE"

        if score >= 50:
            return "SMART MONEY"

        return "NORMAL"
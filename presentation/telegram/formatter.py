class TelegramFormatter:

    def format(self, event: dict) -> str:

        score = event.get("score", 0)
        label = event.get("label", "UNKNOWN")

        token = event.get("token_symbol", "UNKNOWN")
        amount = event.get("amount", 0)
        flow = event.get("flow_type", "unknown")
        cluster = event.get("cluster_size", 0)

        alpha_tag = self._alpha_tag(score)

        return f"""
 <b>SMART MONEY FLOW DETECTED</b>

 Token: <b>{token}</b>
 Amount: <b>{amount} SOL</b>

 Score: <b>{score}/100</b> ({label})
 Alpha Tier: <b>{alpha_tag}</b>

 Flow Type: <b>{flow}</b>
 Cluster: <b>{cluster} wallets</b>

━━━━━━━━━━━━━━
 Why this matters:

• Early smart money activity detected
• Cluster behavior forming
• Above retail noise threshold

━━━━━━━━━━━━━━
 Suggested Action:

{'WATCH ENTRY ZONE' if score > 80 else 'MONITOR'}

━━━━━━━━━━━━━━
 Upgrade:

PRO $50 → real-time filtered flow  
PRO+ $100 → early detection engine  
ALPHA $200 → wallet tracking + copy signals
"""

    def _alpha_tag(self, score: int) -> str:

        if score >= 90:
            return "INSIDER FLOW"

        if score >= 75:
            return "SMART MONEY"

        if score >= 60:
            return "ACCUMULATION ZONE"

        return "NOISE FILTERED"
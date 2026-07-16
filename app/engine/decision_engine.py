class DecisionEngine:

    def decide(self, signal: dict, score: dict):

        amount = signal.get("amount", 0)
        base_score = score.get("score", 0)
        cluster = signal.get("cluster_size", 0)
        flow = signal.get("flow_type", "noise")

    
        if amount < 50:
            return {"action": "DROP", "tier": None}

        if flow == "noise":
            return {"action": "DROP", "tier": None}

    
        context = 0

        if cluster >= 3:
            context += 20

        if cluster >= 5:
            context += 10

        if flow == "smart_accumulation":
            context += 15

        if final_score >= 85:
            return {"action": "ALERT", "tier": "ALPHA", "score": final_score}

        if final_score >= 70:
            return {"action": "ALERT", "tier": "PRO_PLUS", "score": final_score}

        if final_score >= 55:
            return {"action": "ALERT", "tier": "PRO", "score": final_score}

        return {"action": "DROP", "tier": None}
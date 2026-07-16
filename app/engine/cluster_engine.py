from collections import defaultdict, deque
import time


class ClusterEngine:

    WINDOW = 300

    def __init__(self):
        self.buffer = defaultdict(deque)

    def enrich(self, tx, flow):

        token = tx.get(
            "token_symbol",
            "UNKNOWN"
        )

        now = time.time()

        q = self.buffer[token]

        q.append(now)

        while q and now - q[0] > self.WINDOW:
            q.popleft()

        cluster_size = len(q)

        return {
            "flow_type": flow,
            "cluster_size": cluster_size,
            "is_cluster": cluster_size >= 3
        }
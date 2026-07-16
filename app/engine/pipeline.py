import logging

logger = logging.getLogger(__name__)


class MoneyFlowPipeline:
    def __init__(
        self,
        ingestion,
        flow_engine,
        cluster_engine,
        scorer,
        decision_engine,
        trade_manager
    ):
        self.ingestion = ingestion
        self.flow_engine = flow_engine
        self.cluster_engine = cluster_engine
        self.scorer = scorer
        self.decision_engine = decision_engine
        self.trade_manager = trade_manager

    async def process(self, tx_data: dict):

        signature = tx_data.get("signature")

        if not signature:
            return

        if await self.ingestion.is_duplicate(signature):
            return

        flow = self.flow_engine.classify(tx_data)

        cluster = self.cluster_engine.enrich(
            tx_data,
            flow
        )

        enriched_signal = {
            **tx_data,
            **cluster
        }

        score = self.scorer.score(
            enriched_signal,
            tx_data
        )

        action = self.decision_engine.decide(
            enriched_signal,
            score
        )

        logger.info(
            f"Decision={action}"
        )

        if action.get("action") != "ALERT":
            return

        await self.trade_manager.execute_buy_with_retry(enriched_signal)
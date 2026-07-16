class FlowWorker:

    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.running = True

    async def run(self, stream):

        while self.running:

            tx = await stream.get()

            try:
                await self.pipeline.process(tx)

            except Exception as e:
                print(f"[FLOW ERROR] {e}")
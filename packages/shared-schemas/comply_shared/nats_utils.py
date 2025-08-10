import asyncio
import json
import os
from nats.aio.client import Client as NATS
from nats.js import JetStreamContext

NATS_URL = os.getenv("NATS_URL", "nats://localhost:4222")

class NatsBus:
    def __init__(self):
        self.nc = NATS()
        self.js: JetStreamContext | None = None

    async def connect(self):
        await self.nc.connect(servers=[NATS_URL])
        self.js = self.nc.jetstream()

    async def create_stream(self, name: str, subjects: list[str]):
        assert self.js is not None
        try:
            await self.js.stream_info(name)
        except Exception:
            await self.js.add_stream(name=name, subjects=subjects)

    async def publish(self, subject: str, payload: dict):
        assert self.js is not None
        await self.js.publish(subject, json.dumps(payload).encode("utf-8"))

    async def subscribe(self, subject: str, handler):
        # Durable consumer so messages survive restarts
        assert self.js is not None
        sub = await self.js.subscribe(subject, durable=f"{subject.replace('.', '-')}-worker", deliver_policy="all")
        async for msg in sub.messages:
            try:
                data = json.loads(msg.data.decode("utf-8"))
                await handler(data)
                await msg.ack()
            except Exception as e:
                # Retry with nak; JetStream can redeliver
                await msg.nak()

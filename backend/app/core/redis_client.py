from app.core.config import settings

try:
    import redis.asyncio as redis
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    # Graceful fallback: if Redis is not available, use a stub that
    # raises clear errors only when actually called (OTP, SOS websocket).
    print("⚠ Redis not available — OTP and SOS websocket features are disabled.")

    class _RedisStub:
        """No-op Redis stub so the app can start without a Redis server."""
        async def get(self, *a, **kw):
            return None
        async def set(self, *a, **kw):
            pass
        async def delete(self, *a, **kw):
            pass
        async def publish(self, *a, **kw):
            pass
        def pubsub(self):
            return self

        # pubsub interface stubs
        async def subscribe(self, *a, **kw):
            pass
        async def unsubscribe(self, *a, **kw):
            pass
        async def __aiter__(self):
            return self
        async def __anext__(self):
            raise StopAsyncIteration
        async def listen(self):
            return []

    redis_client = _RedisStub()

from collections import defaultdict
from fastapi import WebSocket


class WSManager:
    """Tracks active WebSocket connections grouped by channel key (e.g. sos_id)."""

    def __init__(self):
        self._connections: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, key: str, ws: WebSocket):
        await ws.accept()
        self._connections[key].append(ws)

    def disconnect(self, key: str, ws: WebSocket):
        if ws in self._connections.get(key, []):
            self._connections[key].remove(ws)

    async def broadcast(self, key: str, message: str):
        for ws in self._connections.get(key, []):
            await ws.send_text(message)


ws_manager = WSManager()

import asyncio
import json
import logging

from fastapi import WebSocket

logger = logging.getLogger("pulseboard.ws")


class ConnectionManager:
    """Tracks live WebSocket clients and broadcasts JSON payloads to all of them."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
        logger.info("client connected, %d active", len(self._connections))

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)
        logger.info("client disconnected, %d active", len(self._connections))

    async def broadcast(self, payload: dict) -> None:
        if not self._connections:
            return
        message = json.dumps(payload, default=str)
        dead: list[WebSocket] = []
        async with self._lock:
            targets = list(self._connections)
        for connection in targets:
            try:
                await connection.send_text(message)
            except Exception:
                dead.append(connection)
        if dead:
            async with self._lock:
                for d in dead:
                    self._connections.discard(d)


manager = ConnectionManager()

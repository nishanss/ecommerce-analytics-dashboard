from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ws_manager import manager

router = APIRouter(tags=["live"])


@router.websocket("/ws/live")
async def live_feed(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Client doesn't need to send anything; we just keep the socket
            # open and let the simulator push through `manager.broadcast`.
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)

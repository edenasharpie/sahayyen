from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from core import Core
from core.event import Event
import asyncio
import json

VERSION = "0.1.0"

def create_app(core: Core) -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    :param core: The Core instance to use
    :type core: Core
    :return: The FastAPI application
    :rtype: FastAPI
    """

    app = FastAPI(title=f"Sahayyen v.{VERSION}")

    # define API endpoints with some test functionality
    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/state")
    async def get_all_state():
        return core.state.dump()

    @app.get("/state/{key}")
    async def get_state(key: str):
        return core.state.get(key)

    @app.get("/plugins")
    async def list_plugins():
        return core.plugins.list()

    @app.post("/event")
    async def emit_event(payload: dict):
        event = Event(
            type=payload["type"],
            data=payload.get("data", {}),
            source="api",
        )
        await core.events.emit(event)
        return {"status": "sent"}

    # websocket endpoint for real-time events
    @app.websocket("/ws")
    async def websocket_endpoint(ws: WebSocket):
        await ws.accept()

        queue: asyncio.Queue = asyncio.Queue()

        async def handler(event: Event):
            await queue.put(event)

        # subscribe to all events for now
        core.events.subscribe("*", handler)

        try:
            while True:
                event = await queue.get()
                await ws.send_text(json.dumps({
                    "type": event.type,
                    "data": event.data,
                    "source": event.source,
                    "timestamp": event.timestamp,
                }))
        except WebSocketDisconnect:
            pass
        finally:
            # TODO: unsubscribe the handler
            pass

    return app
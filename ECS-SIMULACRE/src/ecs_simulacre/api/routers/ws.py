"""WebSocket endpoint for real-time execution streaming."""

from __future__ import annotations

import asyncio
import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ecs_simulacre.api.deps import get_engine

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


@router.websocket("/api/ws/execution")
async def ws_execution(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "error": "Invalid JSON"})
                continue

            action = msg.get("action")
            if action != "orchestrate":
                await websocket.send_json({"type": "error", "error": f"Unknown action: {action}"})
                continue

            seed = msg.get("seed", "")
            ws_depth = msg.get("depth", 2)
            ws_breadth = msg.get("breadth", 6)

            if not seed:
                await websocket.send_json({"type": "error", "error": "seed is required"})
                continue

            queue: asyncio.Queue[dict] = asyncio.Queue()

            def on_cycle(event: dict) -> None:
                queue.put_nowait(event)

            engine = get_engine()

            async def run_orchestrate():
                return await asyncio.to_thread(
                    engine.orchestrate, seed, ws_depth, ws_breadth, on_cycle
                )

            task = asyncio.create_task(run_orchestrate())

            try:
                while not task.done():
                    try:
                        event = await asyncio.wait_for(queue.get(), timeout=0.5)
                        await websocket.send_json(event)
                    except asyncio.TimeoutError:
                        continue

                result = await task

                while not queue.empty():
                    event = queue.get_nowait()
                    await websocket.send_json(event)

                await websocket.send_json({
                    "type": "completed",
                    "run_id": result.get("run_id"),
                    "visited_count": result.get("visited_count", 0),
                })
            except Exception as exc:
                logger.exception("Orchestrate WS error")
                await websocket.send_json({"type": "error", "error": str(exc)})

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")

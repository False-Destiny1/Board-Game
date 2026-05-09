import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.simulation.engine import SimulationEngine
from app.models.action import Action, ActionType

router = APIRouter()

_engine: SimulationEngine | None = None
_connections: list[WebSocket] = []


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    _connections.append(websocket)
    try:
        while True:
            msg = json.loads(await websocket.receive_text())
            if msg.get("type") == "player_action":
                a = msg["action"]
                _engine.player_controller.submit_action(
                    Action(
                        agent_id=_engine.player_controller.player_agent.character.id,
                        action_type=ActionType(a["type"]),
                        content=a["content"],
                        target=a.get("target"),
                    )
                )
    except WebSocketDisconnect:
        _connections.remove(websocket)

import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.simulation.engine import SimulationEngine
from app.models.action import Action, ActionType
from app.models.event import GameEvent

router = APIRouter()

_engine: SimulationEngine | None = None
_connections: list[WebSocket] = []


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e
    e.event_bus.subscribe_all(_on_event)


async def _on_event(event: GameEvent):
    payload = json.dumps({
        "type": "game_event",
        "event_type": event.type.value,
        "content": event.content,
        "turn": event.turn,
        "participants": event.participants,
    }, ensure_ascii=False)
    dead: list[WebSocket] = []
    for ws in _connections:
        try:
            await ws.send_text(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _connections.remove(ws)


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

from fastapi import APIRouter
from app.simulation.engine import SimulationEngine
from app.models.action import Action

router = APIRouter(prefix="/api/player", tags=["player"])

_engine: SimulationEngine | None = None


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e


@router.post("/action")
async def submit(action: Action):
    _engine.player_controller.submit_action(action)
    return {"status": "submitted"}


@router.get("/waiting")
async def waiting():
    return {"waiting": _engine.player_controller.is_waiting()}

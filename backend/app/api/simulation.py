from fastapi import APIRouter
from app.simulation.engine import SimulationEngine

router = APIRouter(prefix="/api/simulation", tags=["simulation"])

_engine: SimulationEngine | None = None


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e


@router.post("/start")
async def start(character_id: str | None = None):
    import asyncio
    if character_id:
        for agent in _engine.agents:
            if agent.character.id == character_id:
                _engine.set_player_agent(agent)
                break
    asyncio.create_task(_engine.start())
    return {"status": "started", "player_agent": character_id}


@router.post("/pause")
async def pause():
    _engine.pause()
    return {"status": "paused"}


@router.post("/resume")
async def resume():
    _engine.resume()
    return {"status": "resumed"}


@router.post("/stop")
async def stop():
    _engine.stop()
    return {"status": "stopped"}


@router.get("/status")
async def status():
    return {
        "state": _engine.state.value,
        "turn": _engine.turn,
        "agent_count": len(_engine.agents),
        "speed": _engine._speed,
    }


@router.post("/speed")
async def speed(seconds: float):
    _engine.set_speed(seconds)
    return {"speed": _engine._speed}

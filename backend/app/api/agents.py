from fastapi import APIRouter
from app.simulation.engine import SimulationEngine

router = APIRouter(prefix="/api/agents", tags=["agents"])

_engine: SimulationEngine | None = None


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e


@router.get("/")
async def list_agents():
    return [
        {
            "id": a.character.id,
            "name": a.character.name,
            "class": a.character.character_class,
            "mood": a.character.current_mood,
        }
        for a in _engine.agents
    ]


@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    for a in _engine.agents:
        if a.character.id == agent_id:
            return {
                "id": a.character.id,
                "name": a.character.name,
                "personality": a.character.personality,
                "backstory": a.character.backstory,
                "stats": a.character.stats.model_dump(),
            }
    return {"error": "not found"}

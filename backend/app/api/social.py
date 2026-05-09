from fastapi import APIRouter
from app.simulation.engine import SimulationEngine
from app.social.graph import SocialGraph

router = APIRouter(prefix="/api/social", tags=["social"])

_engine: SimulationEngine | None = None


def set_engine(e: SimulationEngine):
    global _engine
    _engine = e


@router.get("/graph")
async def get_graph():
    return SocialGraph(_engine.rs).get_full_graph(
        [a.character.id for a in _engine.agents]
    )


@router.get("/relationship/{a}/{b}")
async def get_rel(a: str, b: str):
    return {"from": a, "to": b, "score": _engine.rs.get_score(a, b)}

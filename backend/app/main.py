from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.simulation.engine import SimulationEngine
from app.agents.base_agent import BaseAgent
from app.agents.characters.aera import AERA
from app.agents.characters.kane import KANE
from app.agents.characters.lina import LINA
from app.agents.characters.tom import TOM
from app.agents.characters.sera import SERA
from app.agents.characters.gron import GRON
from app.agents.characters.vela import VELA
from app.agents.characters.darl import DARL
from app.api.simulation import router as sim_router, set_engine as set_sim_engine
from app.api.agents import router as agents_router, set_engine as set_agents_engine
from app.api.social import router as social_router, set_engine as set_social_engine
from app.api.player import router as player_router, set_engine as set_player_engine
from app.api.websocket import router as ws_router, set_engine as set_ws_engine

settings = get_settings()


def _init_engine() -> SimulationEngine:
    """Initialize the simulation engine with all 8 agents."""
    engine = SimulationEngine()
    characters = [AERA, KANE, LINA, TOM, SERA, GRON, VELA, DARL]
    for char in characters:
        engine.add_agent(BaseAgent(char, engine.rs))
    return engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = _init_engine()
    for setter in [set_sim_engine, set_agents_engine, set_social_engine,
                   set_player_engine, set_ws_engine]:
        setter(engine)
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5176"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(sim_router)
app.include_router(agents_router)
app.include_router(social_router)
app.include_router(player_router)
app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok"}

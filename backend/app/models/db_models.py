from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Integer, JSON
from app.database import Base


class RelationshipDB(Base):
    __tablename__ = "relationships"
    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_from = Column(String, nullable=False, index=True)
    agent_to = Column(String, nullable=False, index=True)
    score = Column(Float, default=0.0)
    interactions = Column(JSON, default=list)
    last_updated = Column(DateTime, default=datetime.now)


class AgentStateDB(Base):
    __tablename__ = "agent_states"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    character_class = Column(String)
    current_mood = Column(String, default="neutral")
    hp = Column(Integer, default=100)
    mp = Column(Integer, default=50)
    location = Column(String, default="town_square")
    goals = Column(JSON, default=list)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SimulationStateDB(Base):
    __tablename__ = "simulation_state"
    id = Column(Integer, primary_key=True, default=1)
    current_turn = Column(Integer, default=0)
    status = Column(String, default="stopped")
    player_agent_id = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

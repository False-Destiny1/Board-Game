from datetime import datetime
from pydantic import BaseModel, Field


class InteractionRecord(BaseModel):
    turn: int
    description: str
    score_change: float
    timestamp: datetime = Field(default_factory=datetime.now)


class Relationship(BaseModel):
    agent_from: str
    agent_to: str
    score: float = 0.0  # -100 to 100
    interactions: list[InteractionRecord] = []
    last_updated: datetime = Field(default_factory=datetime.now)
